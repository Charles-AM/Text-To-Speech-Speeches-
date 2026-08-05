"""Shared embedded HTML for the reactive orb TTS experience."""

from pathlib import Path

HTML_PAGE = (Path(__file__).resolve().parent / "static_ui.html").read_text(encoding="utf-8")
