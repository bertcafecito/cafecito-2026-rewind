"""Shared archive paths and UTC timestamp helpers."""
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def iso(value: datetime) -> str:
    return value.isoformat(timespec="seconds").replace("+00:00", "Z")
