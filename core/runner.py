"""Ejecutor local de código Python y evaluador automatizado de pruebas."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path
from typing import Any

ERROR_TIPS: dict[str, str] = {
    "SyntaxError": "Revisa paréntesis sin cerrar, dos puntos `:` al final de `def`/`if`/`for`, o comillas sin pareja.",
    "IndentationError": "Python depende de la sangría (4 espacios). Revisa que no haya espacios de más o mezcla de tabs y espacios.",
    "NameError": "Estás usando una variable o función que no existe o tiene un error de ortografía.",
    "TypeError": "Estás operando o pasando un tipo de dato incompatible (ej. sumar texto con número o pasar argumentos incorrectos).",
    "AttributeError": "Ese objeto no tiene el método o atributo que intentas usar. Verifica su tipo con `type(obj)`.",
    "KeyError": "Intentaste acceder a una clave que no existe en un diccionario. Usa `.get(clave, defecto)` si puede faltar.",
    "IndexError": "El índice está fuera del rango de la lista o cadena.",
    "ValueError": "El tipo de dato es correcto, pero su valor no es válido para la operación.",
    "ZeroDivisionError": "División entre cero: valida el denominador antes de dividir.",
    "AssertionError": "Tu función se ejecutó sin fallos de sintaxis, pero el resultado devuelto no coincide con lo esperado por la prueba.",
}

PYMASTER_AI_HELPER = '''"""Helper integrado de PyMaster AI para el Laboratorio Python + Gemini."""
import os
import requests


def ask_gemini(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float = 0.4,
    json_mode: bool = False,
    model: str | None = None,
) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "No hay GEMINI_API_KEY configurada. Ve a la pestaña 'Configuración' y guarda tu clave de Google AI Studio."
        )
    chosen_model = (model or os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")).strip()
    backend = os.environ.get("GEMINI_BACKEND", "auto").strip()
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature},
    }
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    urls = [
        f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent",
        f"https://aiplatform.googleapis.com/v1/publishers/google/models/{chosen_model}:generateContent",
    ]
    if backend == "vertex_express":
        urls.reverse()
    elif not api_key.startswith("AQ."):
        urls = [urls[0]]

    resp = None
    for url in urls:
        resp = requests.post(
            url,
            headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
            json=body,
            timeout=30,
        )
        if resp.ok:
            break
        if resp.status_code not in (400, 401, 403, 404):
            break

    if not resp or not resp.ok:
        code = resp.status_code if resp else "N/A"
        txt = resp.text[:400] if resp else ""
        raise RuntimeError(f"Error Gemini HTTP {code}: {txt}")
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini no devolvió candidatos: {data}")
    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip()
'''


def _detect_error_tip(stderr_or_msg: str) -> str:
    for err_name, tip in ERROR_TIPS.items():
        if err_name in stderr_or_msg:
            return f"💡 Pista rápida ({err_name}): {tip}"
    return ""


def _base_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    if extra:
        env.update(extra)
    return env


def run_free_code(
    code: str,
    timeout: int = 8,
    enable_ai_helper: bool = False,
    api_key: str = "",
    model: str = "gemini-3.8-flash",
    backend: str = "auto",
) -> dict[str, Any]:
    """Ejecuta código Python libremente y captura stdout/stderr."""
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="pymaster_run_") as tmpdir:
        tmp = Path(tmpdir)
        script_path = tmp / "user_script.py"
        script_path.write_text(code, encoding="utf-8")

        extra_env: dict[str, str] = {}
        if enable_ai_helper:
            (tmp / "pymaster_ai.py").write_text(PYMASTER_AI_HELPER, encoding="utf-8")
            extra_env["GEMINI_API_KEY"] = api_key
            extra_env["GEMINI_MODEL"] = model
            extra_env["GEMINI_BACKEND"] = backend
            extra_env["PYTHONPATH"] = str(tmp) + os.pathsep + os.environ.get("PYTHONPATH", "")

        try:
            proc = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(tmp),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=_base_env(extra_env),
            )
            duration_ms = round((time.perf_counter() - t0) * 1000, 1)
            stderr = proc.stderr.strip()
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": proc.stdout,
                "stderr": stderr,
                "duration_ms": duration_ms,
                "error_tip": _detect_error_tip(stderr) if stderr else "",
            }
        except subprocess.TimeoutExpired:
            duration_ms = round((time.perf_counter() - t0) * 1000, 1)
            return {
                "ok": False,
                "returncode": -1,
                "stdout": "",
                "stderr": f"TimeoutError: La ejecución superó el límite de {timeout} segundos. Revisa si hay un bucle infinito.",
                "duration_ms": duration_ms,
                "error_tip": "💡 Revisa tus bucles `while` o `for` para asegurarte de que siempre terminan.",
            }


def run_exercise_tests(
    code: str,
    tests: list[dict[str, Any]],
    timeout: int = 8,
) -> dict[str, Any]:
    """Ejecuta el código del usuario contra la batería de pruebas del ejercicio."""
    t0 = time.perf_counter()
    harness = textwrap.dedent(
        """
        import contextlib
        import io
        import json
        import sys
        import traceback

        with open("tests.json", "r", encoding="utf-8") as f:
            tests = json.load(f)

        with open("solution.py", "r", encoding="utf-8") as f:
            user_source = f.read()

        ns = {"__name__": "user_solution"}
        load_stdout = io.StringIO()
        results = []
        compile_error = None

        try:
            compiled = compile(user_source, "tu_codigo.py", "exec")
            with contextlib.redirect_stdout(load_stdout):
                exec(compiled, ns)
        except Exception:
            compile_error = traceback.format_exc()

        if compile_error:
            report = {
                "all_passed": False,
                "passed_count": 0,
                "total_count": len(tests),
                "compile_error": compile_error,
                "stdout": load_stdout.getvalue(),
                "tests": [
                    {
                        "name": t["name"],
                        "description": t.get("description", ""),
                        "passed": False,
                        "error": "No se pudo ejecutar por error al cargar tu código.",
                    }
                    for t in tests
                ],
            }
        else:
            passed_count = 0
            for t in tests:
                t_out = io.StringIO()
                test_ns = dict(ns)
                try:
                    test_code = compile(t["code"], f"test:{t['name']}", "exec")
                    with contextlib.redirect_stdout(t_out):
                        exec(test_code, test_ns)
                    passed_count += 1
                    results.append(
                        {
                            "name": t["name"],
                            "description": t.get("description", ""),
                            "passed": True,
                            "error": "",
                            "stdout": t_out.getvalue(),
                        }
                    )
                except AssertionError as ae:
                    msg = str(ae).strip() or "La aserción no se cumplió."
                    results.append(
                        {
                            "name": t["name"],
                            "description": t.get("description", ""),
                            "passed": False,
                            "error": f"AssertionError: {msg}",
                            "stdout": t_out.getvalue(),
                        }
                    )
                except Exception:
                    tb = traceback.format_exc()
                    results.append(
                        {
                            "name": t["name"],
                            "description": t.get("description", ""),
                            "passed": False,
                            "error": tb,
                            "stdout": t_out.getvalue(),
                        }
                    )
            report = {
                "all_passed": passed_count == len(tests) and len(tests) > 0,
                "passed_count": passed_count,
                "total_count": len(tests),
                "compile_error": None,
                "stdout": load_stdout.getvalue(),
                "tests": results,
            }

        with open("report.json", "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False)
        """
    ).strip()

    with tempfile.TemporaryDirectory(prefix="pymaster_test_") as tmpdir:
        tmp = Path(tmpdir)
        (tmp / "solution.py").write_text(code, encoding="utf-8")
        (tmp / "tests.json").write_text(json.dumps(tests, ensure_ascii=False), encoding="utf-8")
        (tmp / "harness.py").write_text(harness, encoding="utf-8")

        try:
            proc = subprocess.run(
                [sys.executable, str(tmp / "harness.py")],
                cwd=str(tmp),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=_base_env(),
            )
            duration_ms = round((time.perf_counter() - t0) * 1000, 1)
            report_file = tmp / "report.json"
            if report_file.exists():
                report = json.loads(report_file.read_text(encoding="utf-8"))
                report["duration_ms"] = duration_ms
                first_err = report.get("compile_error") or next(
                    (t["error"] for t in report["tests"] if not t["passed"]), ""
                )
                report["error_tip"] = _detect_error_tip(first_err) if first_err else ""
                return report

            err_text = proc.stderr.strip() or "Error desconocido al evaluar pruebas."
            return {
                "all_passed": False,
                "passed_count": 0,
                "total_count": len(tests),
                "compile_error": err_text,
                "stdout": proc.stdout,
                "tests": [],
                "duration_ms": duration_ms,
                "error_tip": _detect_error_tip(err_text),
            }
        except subprocess.TimeoutExpired:
            duration_ms = round((time.perf_counter() - t0) * 1000, 1)
            return {
                "all_passed": False,
                "passed_count": 0,
                "total_count": len(tests),
                "compile_error": f"TimeoutError: Las pruebas excedieron el límite de {timeout} segundos.",
                "stdout": "",
                "tests": [],
                "duration_ms": duration_ms,
                "error_tip": "💡 Revisa si tienes un bucle infinito o recursión sin caso base.",
            }
