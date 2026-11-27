"""教材扫描页 → 结构化中英段落对照（一次性作者工具，不参与线上运行）。

背景
----
教材两个 PDF 页数一一对应：

* ``中国文化概况批注版 英汉对照版.pdf``：英文正文 + 红色行间中文注释，纯扫描件、无文字层，
  只能 OCR；但它的英文排版清晰，OCR 质量很高。
* ``《中国文化概况》双语版（精读+译文本）.pdf``：中文译文，带一层机器 OCR 文字层，
  排版按页对得上，直接读文字层即可（个别字是康熙部首，需 NFKC 规范化）。

用法::

    python -m scripts.extract_textbook 151-158 163-167
    python -m scripts.extract_textbook 151-158 -o ../app/content/data/ch07_raw.json

产物是「一页 = 若干段落（英文 + 中文）」的 JSON，供人工校对后写成内容模块。
依赖额外安装：``pymupdf``、``pillow``、``rapidocr-onnxruntime``（见 requirements-dev.txt）。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import pymupdf
from PIL import Image, ImageStat
from rapidocr_onnxruntime import RapidOCR

SOURCE_DIR = Path(r"F:\中国文化概况\中国文化概况双语批注版（英汉对照版）")
EN_PDF = SOURCE_DIR / "中国文化概况批注版 英汉对照版.pdf"
ZH_PDF = SOURCE_DIR / "《中国文化概况》双语版（精读+译文本）.pdf"

# 康熙部首 / 兼容字符 → 规范汉字（NFKC 处理不到的那些）
_FIX = {
    "⻄": "西", "⻓": "长", "⻔": "门", "⻜": "飞", "⻅": "见", "⻋": "车",
    "⻢": "马", "⻥": "鱼", "⻦": "鸟", "⻘": "青", "⻩": "黄", "⻰": "龙",
    "⻰": "龙", "⻚": "页", "⻨": "麦", "⻬": "齐", "⻮": "齿", "⻰": "龙",
}


def _render(pno: int, target_w: int = 1700) -> Image.Image:
    """渲染英文页；页面渲染失效时回退到内嵌图片（本书有 9 页属此类）。"""
    doc = pymupdf.open(EN_PDF)
    try:
        pg = doc[pno - 1]
        pix = pg.get_pixmap(dpi=140)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        if sum(ImageStat.Stat(img).mean) / 3 > 250 and pg.get_images(full=False):
            xref = max(pg.get_images(full=True), key=lambda x: x[2] * x[3])[0]
            pix = pymupdf.Pixmap(doc, xref)
            if pix.n > 3:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    finally:
        doc.close()
    if img.width > target_w:
        img = img.resize((target_w, int(img.height * target_w / img.width)), Image.LANCZOS)
    return img


def _clean_zh(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for bad, good in _FIX.items():
        text = text.replace(bad, good)
    return text


def _group_paragraphs(lines: list[dict], limit_gap: float) -> list[list[dict]]:
    """按纵向间距把行聚成段落。"""
    if not lines:
        return []
    groups: list[list[dict]] = [[lines[0]]]
    for prev, cur in zip(lines, lines[1:]):
        if cur["y"] - prev["y"] > limit_gap:
            groups.append([cur])
        else:
            groups[-1].append(cur)
    return groups


def _join_en(lines: list[dict]) -> str:
    """英文按行拼接：行尾连字符断词要接回，其余补空格。"""
    out = ""
    for line in lines:
        piece = line["t"].strip()
        if not piece:
            continue
        if out.endswith("-") and not out.endswith(" -"):
            out = out[:-1] + piece
        elif out:
            out += " " + piece
        else:
            out = piece
    return re.sub(r"\s{2,}", " ", out).strip()


def _join_zh(lines: list[dict]) -> str:
    return "".join(line["t"].strip() for line in lines)


def _split_en(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(])", text)
    return [p.strip() for p in parts if p.strip()]


def _split_zh(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？])", text)
    return [p.strip() for p in parts if p.strip()]


def extract(pages: list[int]) -> list[dict]:
    ocr = RapidOCR()
    zh_doc = pymupdf.open(ZH_PDF)
    result: list[dict] = []
    try:
        for pno in pages:
            img = _render(pno)
            tmp = Path(r"F:\_extract\pairs")
            tmp.mkdir(parents=True, exist_ok=True)
            img_path = tmp / "_tmp.png"
            img.save(img_path)

            lines = []
            for box, text, _score in (ocr(str(img_path))[0] or []):
                xs = [p[0] for p in box]
                ys = [p[1] for p in box]
                lines.append(
                    {"x": int(min(xs)), "y": int(min(ys)), "t": str(text).strip(),
                     "cjk": bool(re.search(r"[\u4e00-\u9fff]", str(text)))}
                )
            lines.sort(key=lambda l: (l["y"], l["x"]))

            # 行间红字注释（整行几乎全是中文）单独留给人工挑词，不混进正文
            body = [l for l in lines if not (l["cjk"] and len(re.findall(r"[A-Za-z]", l["t"])) < 3)]
            gloss = [l for l in lines if l not in body]

            gaps = [b["y"] - a["y"] for a, b in zip(body, body[1:]) if 5 < b["y"] - a["y"] < 80]
            step = sorted(gaps)[len(gaps) // 2] if gaps else 29
            en_paras = [_join_en(g) for g in _group_paragraphs(body, step * 1.55)]
            en_paras = [p for p in en_paras if len(p) > 20]

            zh_lines = []
            for block in zh_doc[pno - 1].get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    txt = _clean_zh("".join(s["text"] for s in line["spans"]).strip())
                    if txt:
                        zh_lines.append({"x": round(line["bbox"][0]), "y": round(line["bbox"][1]), "t": txt})
            zh_lines.sort(key=lambda l: (l["y"], l["x"]))
            zh_gaps = [b["y"] - a["y"] for a, b in zip(zh_lines, zh_lines[1:]) if 2 < b["y"] - a["y"] < 60]
            zh_step = sorted(zh_gaps)[len(zh_gaps) // 2] if zh_gaps else 16
            zh_paras = [_join_zh(g) for g in _group_paragraphs(zh_lines, zh_step * 1.45)]
            zh_paras = [p for p in zh_paras if len(p) > 8]

            result.append({
                "page": pno,
                "en": en_paras,
                "zh": zh_paras,
                "gloss": [g["t"] for g in gloss],
            })
            print(f"p{pno}: EN 段 {len(en_paras)} / ZH 段 {len(zh_paras)} / 注释行 {len(gloss)}")
    finally:
        zh_doc.close()
    return result


def _parse_ranges(tokens: list[str]) -> list[int]:
    pages: list[int] = []
    for token in tokens:
        if "-" in token:
            a, b = token.split("-")
            pages.extend(range(int(a), int(b) + 1))
        else:
            pages.append(int(token))
    return pages


def main() -> int:
    parser = argparse.ArgumentParser(description="抽取教材页面的中英对照段落")
    parser.add_argument("pages", nargs="+", help="页码范围，如 151-158 163")
    parser.add_argument("-o", "--out", default=r"F:\_extract\pairs\raw.json")
    args = parser.parse_args()

    data = extract(_parse_ranges(args.pages))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"已写入 {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
