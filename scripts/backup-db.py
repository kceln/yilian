#!/usr/bin/env python3
"""译练 CET - SQLite 数据库安全备份脚本。

跨平台（Windows / Linux）通用，用于：
- 本地（Windows）一键备份；
- 云端（Linux 容器/宿主机）定时备份。

特性：
- 备份前用 SQLite `PRAGMA integrity_check` 做完整性校验；
- 备份文件按时间戳命名，绝不覆盖原数据库、也不覆盖已有备份；
- 支持自定义备份目录（默认 backend/backups/）；
- 备份的是「复制」，源数据库原样保留，不影响正在运行的服务。

用法：
    python scripts/backup-db.py [--db 数据库路径] [--out 备份目录]
"""

from __future__ import annotations

import argparse
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# 项目根目录：scripts/backup-db.py -> 项目根
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = PROJECT_ROOT / "backend" / "yilian_cet.db"
DEFAULT_OUT = PROJECT_ROOT / "backend" / "backups"


def integrity_check(db_path: Path) -> bool:
    """对 SQLite 数据库做快速完整性校验。"""
    if not db_path.is_file():
        print(f"[错误] 数据库不存在：{db_path}", file=sys.stderr)
        return False
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            row = conn.execute("PRAGMA integrity_check;").fetchone()
        finally:
            conn.close()
    except sqlite3.Error as exc:  # noqa: BLE001
        print(f"[错误] 无法打开数据库：{exc}", file=sys.stderr)
        return False

    ok = row is not None and row[0] == "ok"
    if not ok:
        print(f"[错误] 完整性校验失败：{row}", file=sys.stderr)
    return ok


def backup(db_path: Path, out_dir: Path) -> Path | None:
    if not integrity_check(db_path):
        return None

    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = out_dir / f"yilian_cet.db.bak-{ts}"

    # 用 copy2 复制（保留元数据），复制完成后原库不受影响
    shutil.copy2(db_path, dest)

    size = dest.stat().st_size
    print(f"[完成] 已备份：{db_path}")
    print(f"   -> {dest} ({size} 字节)")
    print(f"[提示] 原数据库未做任何改动，服务可继续运行。")
    return dest


def main() -> int:
    parser = argparse.ArgumentParser(description="备份 SQLite 数据库")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="数据库路径")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="备份目录")
    args = parser.parse_args()

    result = backup(args.db, args.out)
    return 0 if result else 1


if __name__ == "__main__":
    raise SystemExit(main())
