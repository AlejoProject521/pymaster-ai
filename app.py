"""PyMaster AI — Servidor Web Local y Cloud (PWA Móvil + Python + Gemini)."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import mimetypes
import os
import threading
import webbrowser
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from core import curriculum, database as db, gemini_service, runner

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
AUTH_COOKIE_NAME = "pymaster_session"


def _get_access_pin() -> str:
    return os.environ.get("APP_ACCESS_PIN", "").strip()


def _expected_session_token(pin: str) -> str:
    secret = os.environ.get("APP_SESSION_SECRET", f"pymaster-v1-{pin}").encode("utf-8")
    return hmac.new(secret, f"authorized:{pin}".encode("utf-8"), hashlib.sha256).hexdigest()


def _find_exercise(exercise_id: str) -> tuple[dict[str, Any] | None, bool]:
    ex = curriculum.get_exercise_by_id(exercise_id)
    if ex:
        return ex, False
    custom = db.get_custom_challenge(exercise_id)
    if custom:
        return custom, True
    return None, False


def _serialize_exercise_summary(ex: dict[str, Any], progress_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    prog = progress_map.get(ex["id"], {})
    return {
        "id": ex["id"],
        "module_id": ex["module_id"],
        "order": ex.get("order", 999),
        "title": ex["title"],
        "difficulty": ex["difficulty"],
        "xp": ex["xp"],
        "estimated_minutes": ex.get("estimated_minutes", 10),
        "summary": ex.get("summary", ""),
        "why_ai": ex.get("why_ai", ""),
        "status": prog.get("status", "not_started"),
        "attempts": prog.get("attempts", 0),
        "best_review_score": prog.get("best_review_score"),
        "is_custom": bool(ex.get("is_custom", False)),
        "topic": ex.get("topic", ""),
        "style": ex.get("style", ""),
    }


def _serialize_exercise_detail(ex: dict[str, Any], progress_map: dict[str, dict[str, Any]]) -> dict[str, Any]:
    prog = progress_map.get(ex["id"], {})
    return {
        "id": ex["id"],
        "module_id": ex["module_id"],
        "order": ex.get("order", 999),
        "title": ex["title"],
        "difficulty": ex["difficulty"],
        "xp": ex["xp"],
        "estimated_minutes": ex.get("estimated_minutes", 10),
        "summary": ex.get("summary", ""),
        "why_ai": ex.get("why_ai", ""),
        "lesson_md": ex.get("lesson_md", ""),
        "challenge_md": ex.get("challenge_md", ""),
        "starter_code": ex.get("starter_code", ""),
        "saved_code": prog.get("saved_code") or ex.get("starter_code", ""),
        "status": prog.get("status", "not_started"),
        "attempts": prog.get("attempts", 0),
        "hints_used": prog.get("hints_used", 0),
        "best_review_score": prog.get("best_review_score"),
        "is_custom": bool(ex.get("is_custom", False)),
        "tests": [
            {"name": t["name"], "description": t.get("description", "")}
            for t in ex.get("tests", [])
        ],
        "chat_history": db.get_chat_history(ex["id"]),
    }


def _mask_key(key: str) -> str:
    if not key:
        return ""
    if len(key) <= 10:
        return "•" * len(key)
    return f"{key[:5]}{'•' * 12}{key[-4:]}"


class PyMasterHandler(BaseHTTPRequestHandler):
    server_version = "PyMasterAI/2.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        print(f"[PyMaster] {self.address_string()} - {format % args}")

    def _is_authenticated(self) -> bool:
        pin = _get_access_pin()
        if not pin:
            return True
        cookie_hdr = self.headers.get("Cookie", "")
        if not cookie_hdr:
            return False
        cookie = SimpleCookie()
        try:
            cookie.load(cookie_hdr)
        except Exception:
            return False
        morsel = cookie.get(AUTH_COOKIE_NAME)
        if not morsel:
            return False
        return hmac.compare_digest(morsel.value, _expected_session_token(pin))

    def _require_auth(self) -> bool:
        if self._is_authenticated():
            return True
        self._send_json(
            {"error": "Ingresa tu PIN de acceso para usar PyMaster AI.", "auth_required": True},
            HTTPStatus.UNAUTHORIZED,
        )
        return False

    def _send_json(
        self,
        payload: Any,
        status: int = HTTPStatus.OK,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8"))

    def _serve_file(
        self,
        file_path: Path,
        content_type_override: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Archivo no encontrado")
            return
        mime = content_type_override
        if not mime:
            mime, _ = mimetypes.guess_type(str(file_path))
            if file_path.suffix == ".js":
                mime = "application/javascript; charset=utf-8"
            elif file_path.suffix == ".css":
                mime = "text/css; charset=utf-8"
            elif file_path.suffix == ".html":
                mime = "text/html; charset=utf-8"
            elif file_path.suffix == ".json":
                mime = "application/manifest+json; charset=utf-8"
            elif file_path.suffix == ".svg":
                mime = "image/svg+xml"
        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", mime or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        try:
            if path in ("/", "/index.html"):
                self._serve_file(STATIC_DIR / "index.html")
                return

            if path == "/manifest.json":
                self._serve_file(STATIC_DIR / "manifest.json", "application/manifest+json; charset=utf-8")
                return

            if path == "/sw.js":
                self._serve_file(
                    STATIC_DIR / "sw.js",
                    "application/javascript; charset=utf-8",
                    {"Service-Worker-Allowed": "/"},
                )
                return

            if path == "/icon.svg":
                self._serve_file(STATIC_DIR / "icon.svg", "image/svg+xml")
                return

            if path.startswith("/static/"):
                rel = path.removeprefix("/static/").lstrip("/")
                target = (STATIC_DIR / rel).resolve()
                if not str(target).startswith(str(STATIC_DIR.resolve())):
                    self.send_error(HTTPStatus.FORBIDDEN)
                    return
                self._serve_file(target)
                return

            if path == "/api/health":
                self._send_json({"ok": True, "app": "PyMaster AI", "version": "2.0"})
                return

            if path == "/api/auth/status":
                self._send_json(
                    {
                        "pin_required": bool(_get_access_pin()),
                        "authenticated": self._is_authenticated(),
                    }
                )
                return

            if not self._require_auth():
                return

            if path == "/api/bootstrap":
                progress_map = db.get_all_progress()
                custom_list = db.list_custom_challenges()
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json(
                    {
                        "modules": curriculum.MODULES,
                        "exercises": [
                            _serialize_exercise_summary(ex, progress_map)
                            for ex in curriculum.EXERCISES
                        ],
                        "custom_challenges": [
                            _serialize_exercise_summary(c, progress_map) for c in custom_list
                        ],
                        "ai_lab_templates": curriculum.AI_LAB_TEMPLATES,
                        "stats": stats,
                        "pin_protected": bool(_get_access_pin()),
                    }
                )
                return

            if path.startswith("/api/exercise/"):
                ex_id = path.removeprefix("/api/exercise/").strip("/")
                ex, _ = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return
                progress_map = db.get_all_progress()
                self._send_json(_serialize_exercise_detail(ex, progress_map))
                return

            if path == "/api/settings":
                key = db.get_setting("gemini_api_key")
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json(
                    {
                        "has_api_key": bool(key),
                        "masked_api_key": _mask_key(key),
                        "model": db.get_setting("gemini_model", "gemini-2.5-flash"),
                        "daily_goal_xp": stats["daily_goal_xp"],
                        "pin_protected": bool(_get_access_pin()),
                    }
                )
                return

            if path == "/api/progress/export":
                self._send_json(db.export_backup())
                return

            self._send_json({"error": "Ruta no encontrada"}, HTTPStatus.NOT_FOUND)
        except Exception as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.INTERNAL_SERVER_ERROR)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)

        try:
            body = self._read_json()

            if path == "/api/auth/login":
                pin = _get_access_pin()
                if not pin:
                    self._send_json({"ok": True, "authenticated": True})
                    return
                supplied = str(body.get("pin", "")).strip()
                if not hmac.compare_digest(supplied, pin):
                    self._send_json({"error": "PIN incorrecto. Intenta de nuevo."}, HTTPStatus.UNAUTHORIZED)
                    return
                token = _expected_session_token(pin)
                cookie_val = f"{AUTH_COOKIE_NAME}={token}; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000"
                self._send_json(
                    {"ok": True, "authenticated": True},
                    extra_headers={"Set-Cookie": cookie_val},
                )
                return

            if path == "/api/auth/logout":
                cookie_val = f"{AUTH_COOKIE_NAME}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"
                self._send_json(
                    {"ok": True, "authenticated": False},
                    extra_headers={"Set-Cookie": cookie_val},
                )
                return

            if not self._require_auth():
                return

            if path == "/api/exercise/save":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                if ex_id:
                    db.save_code_draft(ex_id, code)
                self._send_json({"ok": True})
                return

            if path == "/api/exercise/run":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                if ex_id:
                    db.record_code_run(ex_id, code)
                res = runner.run_free_code(code, timeout=6)
                self._send_json(res)
                return

            if path == "/api/exercise/test":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                ex, is_custom = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return

                report = runner.run_exercise_tests(code, ex["tests"], timeout=8)
                reward = None
                if report["all_passed"]:
                    reward = db.record_exercise_completed(
                        exercise_id=ex["id"],
                        code=code,
                        xp_reward=int(ex["xp"]),
                        module_exercise_ids=curriculum.get_module_exercise_map(),
                        is_custom=is_custom,
                    )
                else:
                    db.record_code_run(ex["id"], code)

                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json({"report": report, "reward": reward, "stats": stats})
                return

            if path == "/api/exercise/solution":
                ex_id = body.get("exercise_id", "")
                ex, _ = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return
                self._send_json({"solution_code": ex["solution_code"]})
                return

            if path == "/api/ai/hint":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                last_error = body.get("last_error", "")
                hint_level = int(body.get("level", 1))
                ex, _ = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return

                db.increment_hint_usage(ex["id"])

                if db.get_setting("gemini_api_key"):
                    try:
                        res = gemini_service.get_socratic_hint(ex, code, last_error, hint_level)
                        self._send_json(res)
                        return
                    except gemini_service.GeminiError as exc:
                        hints = ex.get("fallback_hints") or []
                        idx = min(max(hint_level - 1, 0), max(len(hints) - 1, 0))
                        fallback = hints[idx] if hints else "Divide el problema en pasos pequeños y valida cada caso."
                        self._send_json(
                            {
                                "hint": f"{fallback}\n\n*(Nota: No se pudo consultar a Gemini ahora: {exc})*",
                                "level": hint_level,
                                "source": "local_fallback",
                            }
                        )
                        return

                hints = ex.get("fallback_hints") or []
                idx = min(max(hint_level - 1, 0), max(len(hints) - 1, 0))
                fallback = hints[idx] if hints else "Revisa las entradas, salidas y casos borde paso a paso."
                self._send_json(
                    {
                        "hint": f"{fallback}\n\n*💡 Conecta tu API Key de Gemini en **Configuración** para recibir pistas personalizadas sobre tu código real.*",
                        "level": hint_level,
                        "source": "local",
                    }
                )
                return

            if path == "/api/ai/explain-error":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                error_text = body.get("error_text", "")
                ex, _ = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return
                res = gemini_service.explain_error(ex, code, error_text)
                self._send_json(res)
                return

            if path == "/api/ai/review":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                ex, _ = _find_exercise(ex_id)
                if not ex:
                    self._send_json({"error": "Ejercicio no encontrado"}, HTTPStatus.NOT_FOUND)
                    return
                review = gemini_service.review_code(ex, code)
                bonus = db.record_review_score(ex["id"], review["score"])
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json({"review": review, "bonus": bonus, "stats": stats})
                return

            if path == "/api/ai/chat":
                ex_id = body.get("exercise_id", "")
                code = body.get("code", "")
                message = (body.get("message") or "").strip()
                ex, _ = _find_exercise(ex_id)
                if not ex or not message:
                    self._send_json({"error": "Datos incompletos"}, HTTPStatus.BAD_REQUEST)
                    return
                history = db.get_chat_history(ex["id"], limit=12)
                reply = gemini_service.chat_mentor(ex, code, history, message)
                db.save_chat_message(ex["id"], "user", message)
                db.save_chat_message(ex["id"], "assistant", reply)
                self._send_json({"reply": reply})
                return

            if path == "/api/ai/chat/clear":
                ex_id = body.get("exercise_id", "")
                if ex_id:
                    db.clear_chat_history(ex_id)
                self._send_json({"ok": True})
                return

            if path == "/api/ai/coach":
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                res = gemini_service.get_daily_coach(stats)
                self._send_json(res)
                return

            if path == "/api/ai/generate-challenge":
                topic = (body.get("topic") or "Decoradores en Python").strip()
                difficulty = (body.get("difficulty") or "Avanzado").strip()
                style = (body.get("style") or "Caso Real de IA").strip()
                challenge = gemini_service.generate_custom_challenge(topic, difficulty, style)
                progress_map = db.get_all_progress()
                self._send_json(
                    {
                        "challenge": _serialize_exercise_summary(challenge, progress_map),
                        "detail": _serialize_exercise_detail(challenge, progress_map),
                    }
                )
                return

            if path == "/api/lab/run":
                code = body.get("code", "")
                res = runner.run_free_code(
                    code,
                    timeout=35,
                    enable_ai_helper=True,
                    api_key=db.get_setting("gemini_api_key"),
                    model=db.get_setting("gemini_model", "gemini-2.5-flash"),
                    backend=db.get_setting("gemini_backend", "auto"),
                )
                self._send_json(res)
                return

            if path == "/api/settings":
                api_key = body.get("api_key")
                if api_key == "" and not body.get("clear_key", False):
                    api_key = None
                db.save_gemini_config(
                    api_key=api_key,
                    model=body.get("model"),
                    daily_goal_xp=body.get("daily_goal_xp"),
                )
                key = db.get_setting("gemini_api_key")
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json(
                    {
                        "ok": True,
                        "has_api_key": bool(key),
                        "masked_api_key": _mask_key(key),
                        "model": db.get_setting("gemini_model", "gemini-2.5-flash"),
                        "daily_goal_xp": stats["daily_goal_xp"],
                        "pin_protected": bool(_get_access_pin()),
                        "stats": stats,
                    }
                )
                return

            if path == "/api/settings/test":
                api_key = (body.get("api_key") or "").strip() or None
                model = (body.get("model") or "").strip() or None
                res = gemini_service.test_connection(api_key=api_key, model=model)
                if api_key:
                    db.save_gemini_config(api_key=api_key, model=res["model"])
                elif res.get("model"):
                    db.set_setting("gemini_model", res["model"])
                self._send_json(res)
                return

            if path == "/api/progress/import":
                db.import_backup(body)
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json({"ok": True, "stats": stats})
                return

            if path == "/api/progress/reset":
                db.reset_progress()
                stats = db.get_dashboard_stats(curriculum.MODULES, curriculum.EXERCISES)
                self._send_json({"ok": True, "stats": stats})
                return

            self._send_json({"error": "Endpoint no encontrado"}, HTTPStatus.NOT_FOUND)
        except gemini_service.GeminiError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
        except Exception as exc:
            self._send_json({"error": f"Error interno: {exc}"}, HTTPStatus.INTERNAL_SERVER_ERROR)


def _is_cloud_env() -> bool:
    return any(
        os.environ.get(var)
        for var in ("PORT", "RENDER", "RAILWAY_ENVIRONMENT", "SPACE_ID", "FLY_APP_NAME")
    )


def run_server(host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True) -> None:
    db.init_db()
    server = ThreadingHTTPServer((host, port), PyMasterHandler)
    display_host = "127.0.0.1" if host == "0.0.0.0" else host
    url = f"http://{display_host}:{port}"
    print("=" * 60)
    print(f"  🐍 PyMaster AI v2.0 — Python Master + Gemini IA (PWA)")
    print(f"  🌐 Escuchando en: http://{host}:{port}")
    if _get_access_pin():
        print("  🔒 Protección por PIN activada (APP_ACCESS_PIN)")
    if not _is_cloud_env():
        print(f"  👉 Abre en tu navegador: {url}")
    print("=" * 60)

    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PyMaster] Servidor detenido. ¡Sigue practicando mañana!")
    finally:
        server.server_close()


if __name__ == "__main__":
    cloud = _is_cloud_env()
    default_host = "0.0.0.0" if cloud else "127.0.0.1"
    default_port = int(os.environ.get("PORT", "8765"))

    parser = argparse.ArgumentParser(description="Servidor PyMaster AI (Local y Cloud)")
    parser.add_argument("--host", default=default_host)
    parser.add_argument("--port", type=int, default=default_port)
    parser.add_argument("--no-browser", action="store_true", default=cloud)
    args = parser.parse_args()
    run_server(host=args.host, port=args.port, open_browser=not args.no_browser)
