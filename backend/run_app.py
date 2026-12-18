"""Lanzador del .exe: arranca el servidor y abre el navegador."""

import sys
import threading
import webbrowser

import uvicorn

if getattr(sys, "frozen", False):
    sys.path.insert(0, sys._MEIPASS)  # type: ignore[attr-defined]

from src.main import app  # noqa: E402


def _open_browser() -> None:
    webbrowser.open("http://127.0.0.1:8000")


if __name__ == "__main__":
    threading.Timer(2.0, _open_browser).start()
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")