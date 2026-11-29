#!/usr/bin/env python3
"""译练 CET - SQLite 数据库恢复脚本。

跨平台（Windows / Linux）通用。

特性：
- 恢复前【自动备份当前数据库】（即使当前库损坏也会尝试原样复制）；
- 恢复后做完整性校验，失败则提示并保留现场；
- 绝不删除现有正式学习记录（除非你显式确认目标就是覆盖）。

用法：
    # 恢复某个备份到默认数据库（恢复前自动备份当前库）
    python scripts/restore-db.py --from backend/backups/yilian_cet.db.bak-20261201-120000

    # 恢复到指定路径
    python scripts/restore-db.py --from <备份文件> --to <目标库路径>
"""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = PROJECT_ROOT / "backend" / "yilian_cet.db"


def _integrity_ok(db_path: Path) -> bool:
    if not db_path.is_file():
        return False
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            row = conn.execute("PRAGMA integrity_check;").fetchone()
        finally:
            conn.close()
    except sqlite3.Error:  # noqa: BLE001
        return False
    return row is not None and row[0] == "ok"


def pre_backup(current_db: Path) -> Path | None:
    """恢复前自动备份当前数据库，返回备份路径（若当前库不存在则返回 None）。"""
    if not current_db.is_file():
        print(f"[提示] 当前数据库不存在（{current_db}），跳过自动备份。")
        return None

    bak_dir = current_db.parent / "backups"
    bak_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = bak_dir / f"yilian_cet.db.pre-restore-{ts}"

    # 原样复制（即使库损坏也保留现场，供人工排查）
    shutil.copy2(current_db, dest)
    print(f"[安全] 已自动备份当前数据库 -> {dest}")
    return dest


def restore(src: Path, dst: Path) -> bool:
    if not src.is_file():
        print(f"[错误] 备份文件不存在：{src}", file=sys.stderr)
        return False

    # 恢复前校验备份文件本身是否完整
    if not _integrity_ok(src):
        print(f"[错误] 备份文件完整性校验失败，拒绝恢复：{src}", file=sys.stderr)
        return False

    # 恢复前自动备份当前库
    pre_backup(dst)

    # 覆盖式恢复
    shutil.copy2(src, dst)

    # 恢复后校验
    if not _integrity_ok(dst):
        print("[错误] 恢复后完整性校验失败，请检查备份文件是否与当前版本兼容。", file=sys.stderr)
        return False

    print(f"[完成] 已恢复数据库：{dst}")
    print(f"   <- {src} ({src.stat().st_size} 字节)")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="恢复 SQLite 数据库（恢复前自动备份当前库）")
    parser.add_argument("--from", dest="src", type=Path, required=True, help="备份文件路径")
    parser.add_argument("--to", dest="dst", type=Path, default=DEFAULT_DB, help="目标数据库路径")
    args = parser.parse_args()

    if not restore(args.src, args.dst):
        return 1
    print("[提示] 若服务正在运行，恢复后请重启服务使数据生效。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
