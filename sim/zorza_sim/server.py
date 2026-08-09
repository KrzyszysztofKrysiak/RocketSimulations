"""Lokalne API silnika — most miedzy interfejsem a obliczeniami.

Aplikacja desktopowa (i tryb dev landinga) rozmawia z silnikiem przez ten
serwer. Zasada z projektu zostaje w mocy: **interfejs niczego nie liczy** —
kazda liczba przychodzi z silnika.

Slucha WYLACZNIE na 127.0.0.1. Biblioteka standardowa, zero zaleznosci —
zeby dalo sie to spakowac do jednego pliku wykonywalnego.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import yaml

from .params import Params, default_overrides_path, default_status_path
from .status import (
    FrozenParameterError,
    StatusRegistry,
    UnknownParameterError,
    apply_overrides,
    get_path,
    load_overrides,
    save_overrides,
)

#: Silnik slucha wylacznie na petli zwrotnej, wiec przepuszczamy KAZDY origin
#: z petli zwrotnej — inaczej kazdy nowy port dev (landing 5173, aplikacja 5273,
#: podglad 4173, port efemeryczny powloki) trzeba by dopisywac recznie, a objaw
#: jest mylacy: "TypeError: Failed to fetch" bez slowa o CORS.
_LOOPBACK = re.compile(r"^http://(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$")


def _origin_dozwolony(origin: str | None) -> bool:
    return bool(origin) and bool(_LOOPBACK.match(origin))


class Engine:
    """Stan silnika: sciezki, rejestr statusow, nadpisania."""

    def __init__(self, params_path: str | Path, repo: str | Path = "."):
        self.params_path = Path(params_path).resolve()
        self.repo = Path(repo).resolve()
        self.status_path = default_status_path(self.params_path)
        self.overrides_path = default_overrides_path(self.params_path)
        self._lock = threading.Lock()

    # -- odczyt --

    def base(self) -> dict[str, Any]:
        return yaml.safe_load(self.params_path.read_text(encoding="utf-8"))

    def registry(self) -> StatusRegistry:
        return StatusRegistry.load(self.status_path)

    def overrides(self) -> dict[str, Any]:
        return load_overrides(self.overrides_path)

    def effective(self) -> dict[str, Any]:
        ov = self.overrides()
        base = self.base()
        return apply_overrides(base, ov, self.registry()) if ov else base

    def params(self) -> Params:
        return Params.from_dict(self.effective())

    def view(self) -> dict[str, Any]:
        base, ov, reg = self.base(), self.overrides(), self.registry()
        effective = apply_overrides(base, ov, reg) if ov else base
        rows = reg.as_view(effective)
        for row in rows:
            row["overridden"] = row["path"] in ov
            if row["overridden"]:
                row["base_value"] = get_path(base, row["path"])
        return {
            "vehicle": base.get("meta", {}).get("vehicle"),
            "revision": base.get("meta", {}).get("revision"),
            "params_path": str(self.params_path),
            "overrides_path": str(self.overrides_path),
            "overrides": ov,
            "parameters": rows,
            "counts": _counts(rows),
        }

    # -- zapis --

    def set_value(self, path: str, value: Any) -> dict[str, Any]:
        with self._lock:
            ov = dict(self.overrides())
            ov[path] = value
            apply_overrides(self.base(), ov, self.registry())   # waliduje przed zapisem
            save_overrides(self.overrides_path, ov)
        return self.view()

    def set_status(self, path: str, status: str, reason: str, unfreeze: bool = False) -> dict[str, Any]:
        with self._lock:
            reg = self.registry()
            reg.set_status(path, status, reason=reason, unfreeze=unfreeze)
            reg.save(self.status_path)
        return self.view()

    def reset(self, path: str | None = None) -> dict[str, Any]:
        with self._lock:
            ov = dict(self.overrides())
            if path:
                ov.pop(path, None)
            else:
                ov = {}
            save_overrides(self.overrides_path, ov)
        return self.view()

    # -- akcje --

    def recompute(self) -> dict[str, Any]:
        from .report.landing_json import write_dashboard

        out = self.repo / "public" / "data" / "sim"
        path = write_dashboard(self.params(), str(self.repo), str(out))
        return {"dashboard": str(path)}

    def cad_export(self, formats: list[str] | None = None) -> dict[str, Any]:
        from .cadexport import FORMATS, export_all

        return export_all(
            self.params(), self.repo / "release" / "cad",
            formats=formats or list(FORMATS), repo=self.repo)

    def reveal(self, target: str) -> dict[str, Any]:
        """Otwiera katalog/plik w menedzerze plikow — tylko wewnatrz repo."""
        path = Path(target).resolve()
        if not str(path).startswith(str(self.repo)):
            raise PermissionError(f"sciezka poza projektem: {path}")
        if not path.exists():
            raise FileNotFoundError(str(path))
        if sys.platform == "darwin":
            cmd = ["open", str(path)]
        elif sys.platform.startswith("win"):
            cmd = ["explorer", str(path)]
        else:
            cmd = ["xdg-open", str(path)]
        subprocess.Popen(cmd)
        return {"opened": str(path)}


def _counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        out[row["status"]] = out.get(row["status"], 0) + 1
    out["editable"] = sum(1 for r in rows if r["editable"])
    out["locked"] = sum(1 for r in rows if not r["editable"])
    return out


def make_handler(engine: Engine, static_dir: Path | None):
    class Handler(BaseHTTPRequestHandler):
        server_version = "zorza-engine"

        def log_message(self, fmt, *args):  # cisza w konsoli aplikacji
            pass

        # -- pomocnicze --

        def _cors(self) -> None:
            origin = self.headers.get("Origin")
            if _origin_dozwolony(origin):
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")

        def _json(self, payload: Any, code: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._cors()
            self.end_headers()
            self.wfile.write(body)

        def _body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length") or 0)
            if not length:
                return {}
            return json.loads(self.rfile.read(length).decode("utf-8"))

        # -- trasy --

        def do_OPTIONS(self):  # noqa: N802
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_GET(self):  # noqa: N802
            route = urlparse(self.path).path
            try:
                if route == "/api/health":
                    return self._json({"ok": True, "repo": str(engine.repo)})
                if route == "/api/params":
                    return self._json(engine.view())
                if route == "/api/dashboard":
                    path = engine.repo / "public" / "data" / "sim" / "dashboard.json"
                    if not path.exists():
                        engine.recompute()
                    return self._json(json.loads(path.read_text(encoding="utf-8")))
            except Exception as exc:
                return self._error(exc)
            return self._static(route)

        def do_POST(self):  # noqa: N802
            route = urlparse(self.path).path
            try:
                body = self._body()
                if route == "/api/params/set":
                    return self._json(engine.set_value(body["path"], body["value"]))
                if route == "/api/params/status":
                    return self._json(engine.set_status(
                        body["path"], body["status"], body.get("reason", ""),
                        bool(body.get("unfreeze", False))))
                if route == "/api/params/reset":
                    return self._json(engine.reset(body.get("path")))
                if route == "/api/recompute":
                    return self._json(engine.recompute())
                if route == "/api/cad/export":
                    return self._json(engine.cad_export(body.get("formats")))
                if route == "/api/reveal":
                    return self._json(engine.reveal(body["path"]))
            except Exception as exc:
                return self._error(exc)
            return self._json({"error": f"nieznana trasa {route}"}, 404)

        # -- bledy i pliki --

        def _error(self, exc: Exception):
            if isinstance(exc, FrozenParameterError):
                return self._json({"error": str(exc), "kind": "frozen"}, 409)
            if isinstance(exc, UnknownParameterError):
                return self._json({"error": str(exc), "kind": "unknown"}, 404)
            if isinstance(exc, PermissionError):
                return self._json({"error": str(exc), "kind": "forbidden"}, 403)
            if isinstance(exc, (ValueError, KeyError)):
                return self._json({"error": str(exc), "kind": "invalid"}, 400)
            return self._json({"error": f"{type(exc).__name__}: {exc}", "kind": "internal"}, 500)

        def _static(self, route: str):
            if static_dir is None:
                return self._json({"error": "brak zbudowanego interfejsu"}, 404)
            rel = route.lstrip("/") or "index.html"
            target = (static_dir / rel).resolve()
            if not str(target).startswith(str(static_dir.resolve())) or not target.is_file():
                target = static_dir / "index.html"     # SPA fallback
            if not target.is_file():
                return self._json({"error": "brak pliku"}, 404)
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", _mime(target))
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return Handler


_MIME = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript",
    ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml",
    ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
    ".woff2": "font/woff2", ".glb": "model/gltf-binary",
}


def _mime(path: Path) -> str:
    return _MIME.get(path.suffix.lower(), "application/octet-stream")


def _powiedz(tekst: str) -> None:
    """Wypisuje komunikat, nawet gdy nie ma dokad.

    W wersji spakowanej bez konsoli (PyInstaller, tryb okienkowy na Windows)
    `sys.stdout` bywa `None` — zwykly `print` wywala wtedy caly silnik przy
    starcie, i to tylko na jednym systemie.
    """
    strumien = sys.stdout or sys.stderr
    if strumien is None:
        return
    try:
        strumien.write(tekst + "\n")
        strumien.flush()
    except Exception:
        pass


def build_server(params_path: str | Path, repo: str | Path = ".", port: int = 8765,
                 static_dir: str | Path | None = None) -> ThreadingHTTPServer:
    engine = Engine(params_path, repo)
    # Interfejs aplikacji desktopowej (dist-desktop / resources/ui) — NIE landing.
    static = Path(static_dir) if static_dir else (engine.repo / "dist-desktop")
    handler = make_handler(engine, static if static.exists() else None)
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


def serve(params_path: str | Path, repo: str | Path = ".", port: int = 8765,
          static_dir: str | Path | None = None) -> None:
    httpd = build_server(params_path, repo, port, static_dir)
    host, real_port = httpd.server_address[0], httpd.server_address[1]
    _powiedz(f"silnik ZORZA na http://{host}:{real_port}  (repo: {Path(repo).resolve()})")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
