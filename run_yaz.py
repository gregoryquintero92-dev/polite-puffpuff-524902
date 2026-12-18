"""Arranque local de YAZ: instala lo necesario y sirve la app en un solo puerto."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND_DIST = ROOT / "frontend" / "dist"
VENV = BACKEND / ".venv"
APP_URL = "http://127.0.0.1:8000"
HEALTH_URL = f"{APP_URL}/api/health"
APP_NAME = "YAZ AFFILIATE AI"


def python_in_venv() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def run(command: list[str], *, cwd: Path = ROOT) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def ensure_backend_environment() -> Path:
    requirements = BACKEND / "requirements.txt"
    if not requirements.is_file():
        raise RuntimeError(f"No encontré {requirements}.")

    venv_python = python_in_venv()
    if not venv_python.is_file():
        print("Creando el entorno local de Python…", flush=True)
        run([sys.executable, "-m", "venv", str(VENV)])

    marker = VENV / ".yaz-requirements.sha256"
    requirements_hash = hashlib.sha256(requirements.read_bytes()).hexdigest()
    current_hash = (
        marker.read_text(encoding="utf-8").strip() if marker.is_file() else ""
    )
    if current_hash != requirements_hash:
        print("Instalando/verificando dependencias del backend…", flush=True)
        run(
            [
                str(venv_python),
                "-m",
                "pip",
                "install",
                "--disable-pip-version-check",
                "-r",
                str(requirements),
            ],
            cwd=BACKEND,
        )
        marker.write_text(requirements_hash + "\n", encoding="utf-8")

    env_file = BACKEND / ".env"
    example_env = ROOT / ".env.example"
    if not env_file.exists() and example_env.is_file():
        env_file.write_bytes(example_env.read_bytes())
        print(
            "Creé backend/.env desde la plantilla; no se sobrescriben configuraciones existentes."
        )
    return venv_python


def read_health() -> dict | None:
    try:
        request = urllib.request.Request(
            HEALTH_URL, headers={"Accept": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=1.5) as response:
            if response.status != 200:
                return None
            value = json.loads(response.read().decode("utf-8"))
            return value if isinstance(value, dict) else None
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return None


def is_yaz_running() -> bool:
    health = read_health()
    return bool(
        health and health.get("status") == "ok" and health.get("app") == APP_NAME
    )


def port_is_open() -> bool:
    try:
        with socket.create_connection(("127.0.0.1", 8000), timeout=0.5):
            return True
    except OSError:
        return False


def wait_for_app(process: subprocess.Popen, timeout_seconds: int = 45) -> bool:
    deadline = time.monotonic() + timeout_seconds
    while time.monotonic() < deadline:
        if process.poll() is not None:
            print(
                f"El servidor terminó con código {process.returncode}.", file=sys.stderr
            )
            return False
        if is_yaz_running():
            try:
                with urllib.request.urlopen(APP_URL, timeout=3) as response:
                    page = response.read(256 * 1024)
                    if response.status == 200 and b"YAZ" in page:
                        return True
            except (OSError, urllib.error.URLError):
                pass
        time.sleep(0.25)
    return False


def stop_process(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=3)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inicia YAZ AFFILIATE AI localmente.")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="No abrir el navegador automáticamente.",
    )
    parser.add_argument(
        "--host", default="127.0.0.1", help="Interfaz de red para Uvicorn."
    )
    args = parser.parse_args()

    if sys.version_info < (3, 10):
        print("YAZ requiere Python 3.10 o superior.", file=sys.stderr)
        return 1
    if not (FRONTEND_DIST / "index.html").is_file():
        print(
            "No encuentro frontend/dist/index.html. Usa el ZIP completo o reconstruye la interfaz con npm ci y npm run build.",
            file=sys.stderr,
        )
        return 1

    try:
        venv_python = ensure_backend_environment()
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"No pude preparar el backend: {exc}", file=sys.stderr)
        print(
            "Comprueba que Python y el acceso a Internet estén disponibles.",
            file=sys.stderr,
        )
        return 1

    if is_yaz_running():
        print(f"YAZ ya está activo en {APP_URL}; reutilizo el servidor existente.")
        if not args.no_browser:
            webbrowser.open(APP_URL)
        return 0
    if port_is_open():
        print(
            "El puerto 8000 está ocupado por otro programa. Ciérralo y vuelve a iniciar YAZ.",
            file=sys.stderr,
        )
        return 1

    command = [
        str(venv_python),
        "-m",
        "uvicorn",
        "src.main:app",
        "--host",
        args.host,
        "--port",
        "8000",
    ]
    print("Iniciando el backend y la interfaz local…", flush=True)
    try:
        process = subprocess.Popen(command, cwd=BACKEND)
    except OSError as exc:
        print(f"No pude iniciar Uvicorn: {exc}", file=sys.stderr)
        return 1

    try:
        if not wait_for_app(process):
            print(
                f"YAZ no respondió en {APP_URL}. Revisa los mensajes de Uvicorn anteriores.",
                file=sys.stderr,
            )
            stop_process(process)
            return 1
        print(f"YAZ está listo: {APP_URL}", flush=True)
        if not args.no_browser:
            opened = webbrowser.open(APP_URL)
            if not opened:
                print(f"Abre manualmente {APP_URL} en tu navegador.")
        print(
            "Mantén abierta esta ventana para seguir usando YAZ; Ctrl+C detiene el servidor.",
            flush=True,
        )
        return process.wait()
    except KeyboardInterrupt:
        print("\nDeteniendo YAZ…", flush=True)
        stop_process(process)
        return 0
    finally:
        if process.poll() is None:
            stop_process(process)


if __name__ == "__main__":
    raise SystemExit(main())
