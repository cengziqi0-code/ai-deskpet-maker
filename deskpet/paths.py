from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WEB_DIR = ROOT / "web"


def db_path() -> Path:
    """SQLite 路径。测试可用环境变量 DESKPET_DB 覆盖到临时目录。"""
    override = os.environ.get("DESKPET_DB")
    return Path(override) if override else DATA_DIR / "deskpet.db"
