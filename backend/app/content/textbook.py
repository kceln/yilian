"""教材配套素材加载器（《中国文化概况》，已获公开授权）。

教材正文与逐句标注属于受版权保护的转录内容，已按「方案 B」迁移到本地私有数据
目录 ``backend/data/textbook/``（该目录已加入 .gitignore，不随代码入库）。

本模块不再内联教材正文，而是从私有目录动态加载 5 个数据模块，并组装出
``TEXTBOOK_ARTICLES`` 供导入脚本 ``scripts/import_textbook.py`` 使用。

目录结构
--------
::

    backend/data/textbook/           # 私有数据目录，不提交到 Git
        textbook.py                  # 概述章 2 篇 + 汇总（引用其余 4 个模块）
        textbook_ch07.py             # 第 7 章 传统节日
        textbook_ch08.py             # 第 8 章 食物特点 / 地方菜系
        textbook_ch08b.py            # 第 8 章 茶文化
        textbook_ch08c.py            # 第 8 章 酒文化 / 餐桌礼仪

加载约定
--------
- 5 个文件各自 ``from app.models.article import (...)``，依赖应用内的枚举，因此仍以
  ``importlib`` 在应用进程内加载（``app`` 包必须已在 ``sys.path`` 上）。
- ``textbook.py`` 不再从 ``app.content`` 导入其余章节；那 4 个文章列表由本加载器
  先加载后注入为主模块属性，再 exec 主模块完成汇总。
- 任一私有文件缺失时，本模块会在导入期抛出 ``FileNotFoundError``，明确提示
  尚未准备教材数据，而不是静默给出空列表。
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

# backend/data/textbook 相对 backend/ 根目录
_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "textbook"


def _load_module(name: str, filename: str) -> Any:
    """按文件名从私有目录加载一个教材数据模块。"""
    path = _DATA_DIR / filename
    if not path.is_file():
        raise FileNotFoundError(
            f"教材私有数据文件缺失：{path}。"
            "教材正文已迁移到本地私有目录（不随代码入库），"
            "请确认该目录存在对应文件后再运行导入。"
        )
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"无法加载教材数据模块：{path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_all() -> tuple[list[dict[str, Any]], str, Any]:
    """加载 5 个私有模块并组装最终文章列表，保持与迁移前完全一致的顺序。"""
    ch07 = _load_module("_tb_ch07", "textbook_ch07.py")
    ch08 = _load_module("_tb_ch08", "textbook_ch08.py")
    ch08b = _load_module("_tb_ch08b", "textbook_ch08b.py")
    ch08c = _load_module("_tb_ch08c", "textbook_ch08c.py")

    main_spec = importlib.util.spec_from_file_location(
        "_tb_main", _DATA_DIR / "textbook.py"
    )
    if main_spec is None or main_spec.loader is None:
        raise ImportError(f"无法加载教材主模块：{_DATA_DIR / 'textbook.py'}")
    main = importlib.util.module_from_spec(main_spec)
    # 注入其余章节的文章列表，供主模块汇总使用（主模块已不再自行 import）
    main.CHAPTER7_ARTICLES = ch07.CHAPTER7_ARTICLES
    main.CH08_ARTICLES = ch08.CH08_ARTICLES
    main.CH08_TEA_ARTICLES = ch08b.CH08_TEA_ARTICLES
    main.CH08_WINE_ARTICLES = ch08c.CH08_WINE_ARTICLES
    main_spec.loader.exec_module(main)

    return list(main.TEXTBOOK_ARTICLES), main.TEXTBOOK_LABEL, main.TEXTBOOK_SOURCE


_TEXTBOOK_ARTICLES, TEXTBOOK_LABEL, TEXTBOOK_SOURCE = _load_all()

TEXTBOOK_ARTICLES: list[dict[str, Any]] = _TEXTBOOK_ARTICLES
