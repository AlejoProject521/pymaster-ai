"""Servicio de integración directa con Google Gemini API (AI Studio y Vertex AI Express Mode)."""

from __future__ import annotations

import json
import re
import time
import uuid
from typing import Any

import requests

from core import database as db
from core.runner import run_exercise_tests

AISTUDIO_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
VERTEX_EXPRESS_BASE_URL = "https://aiplatform.googleapis.com/v1/publishers/google"
DEFAULT_MODEL = "gemini-3.8-flash"
DEFAULT_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-3.6-flash",
]


class GeminiError(Exception):
    """Error controlado al comunicarse con la API de Gemini."""


def _get_credentials(api_key: str | None = None, model: str | None = None) -> tuple[str, str]:
    key = (api_key if api_key is not None else db.get_setting("gemini_api_key")).strip()
    mdl = (model if model is not None else db.get_setting("gemini_model", DEFAULT_MODEL)).strip()
    if not key:
        raise GeminiError(
            "Aún no has configurado tu API Key de Gemini. Ve a la pestaña 'Configuración' para agregarla en 10 segundos."
        )
    return key, mdl or DEFAULT_MODEL


def _build_url(target_model: str, backend: str) -> str:
    if backend == "vertex_express":
        return f"{VERTEX_EXPRESS_BASE_URL}/models/{target_model}:generateContent"
    return f"{AISTUDIO_BASE_URL}/models/{target_model}:generateContent"


def _extract_err(resp: requests.Response) -> str:
    try:
        data = resp.json()
        if isinstance(data, list) and data:
            data = data[0]
        return data.get("error", {}).get("message", resp.text[:300])
    except Exception:
        return resp.text[:300]


def _model_version_tuple(name: str) -> tuple[int, int]:
    m = re.search(r"gemini-(\d+)(?:\.(\d+))?", name.lower())
    if not m:
        return (0, 0)
    return (int(m.group(1)), int(m.group(2) or 0))


def list_available_models(api_key: str | None = None) -> list[str]:
    """Consulta los modelos Gemini disponibles para generateContent ordenados del más reciente al más antiguo."""
    key, _ = _get_credentials(api_key=api_key)
    try:
        resp = requests.get(
            f"{AISTUDIO_BASE_URL}/models",
            headers={"x-goog-api-key": key},
            timeout=15,
        )
    except requests.RequestException:
        return list(DEFAULT_MODELS)

    if not resp.ok:
        if key.startswith("AQ."):
            return list(DEFAULT_MODELS)
        raise GeminiError(f"No se pudieron listar modelos (HTTP {resp.status_code}): {_extract_err(resp)}")

    models = []
    for item in resp.json().get("models", []):
        methods = item.get("supportedGenerationMethods", [])
        name = item.get("name", "").replace("models/", "")
        low = name.lower()
        if "generateContent" not in methods or "gemini" not in low:
            continue
        if any(skip in low for skip in ("embedding", "imagen", "veo", "aqa", "tts", "image", "audio", "live", "robotics", "computer-use")):
            continue
        models.append(name)

    def rank_key(m: str) -> tuple[int, int, int, str]:
        low = m.lower()
        major, minor = _model_version_tuple(low)
        # Preferir Flash estables más nuevos, luego Flash-Lite, luego Pro, evitando exp/preview antiguos
        is_preview = 1 if ("preview" in low or "exp" in low) else 0
        if "flash" in low and "lite" not in low:
            tier = 0
        elif "flash-lite" in low:
            tier = 1
        elif "pro" in low:
            tier = 2
        else:
            tier = 3
        return (tier, is_preview, -(major * 100 + minor), m)

    return sorted(models, key=rank_key) if models else list(DEFAULT_MODELS)


def _extract_json(text: str) -> Any:
    cleaned = text.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, re.IGNORECASE)
    if match:
        cleaned = match.group(1).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            return json.loads(cleaned[start : end + 1])
        raise


def generate_text(
    prompt: str,
    system_instruction: str | None = None,
    temperature: float = 0.5,
    json_mode: bool = False,
    history: list[dict[str, str]] | None = None,
    api_key: str | None = None,
    model: str | None = None,
) -> str:
    """Llama a Gemini generateContent priorizando AI Studio (nivel gratuito) y con respaldo a Vertex Express."""
    key, mdl = _get_credentials(api_key=api_key, model=model)

    contents: list[dict[str, Any]] = []
    if history:
        for msg in history:
            role = "model" if msg.get("role") in ("assistant", "model") else "user"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    body: dict[str, Any] = {
        "contents": contents,
        "generationConfig": {"temperature": temperature},
    }
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    def _post(target_model: str, backend: str) -> requests.Response:
        return requests.post(
            _build_url(target_model, backend),
            headers={"Content-Type": "application/json", "x-goog-api-key": key},
            json=body,
            timeout=45,
        )

    saved_backend = db.get_setting("gemini_backend", "auto")
    if saved_backend == "vertex_express":
        backends_to_try = ["vertex_express", "aistudio"]
    elif key.startswith("AQ."):
        # Las claves AQ.* desde mayo 2026 son Auth Keys de AI Studio (gratis) o Vertex Express; probar AI Studio primero
        backends_to_try = ["aistudio", "vertex_express"]
    else:
        backends_to_try = ["aistudio"]

    errors_by_backend: list[str] = []
    resp: requests.Response | None = None

    for backend in backends_to_try:
        # Armar lista de modelos a intentar en este backend: primero el pedido, luego los reales de la cuenta / defaults
        candidate_models = [mdl]
        if backend == "aistudio":
            try:
                live_models = list_available_models(api_key=key)
            except Exception:
                live_models = []
            for m in live_models[:4] + DEFAULT_MODELS:
                if m not in candidate_models:
                    candidate_models.append(m)
        else:
            for m in DEFAULT_MODELS:
                if m not in candidate_models:
                    candidate_models.append(m)

        backend_resp: requests.Response | None = None
        for cand_model in candidate_models:
            try:
                attempt_resp = _post(cand_model, backend)
            except requests.RequestException as exc:
                raise GeminiError(f"Error de red al conectar con Gemini: {exc}") from exc

            backend_resp = attempt_resp
            if attempt_resp.ok:
                resp = attempt_resp
                db.set_setting("gemini_backend", backend)
                if cand_model != mdl:
                    db.set_setting("gemini_model", cand_model)
                break

            # Si el modelo no existe (404), fue deprecado o tiene pico temporal de demanda (503/429), probar el siguiente modelo
            if attempt_resp.status_code in (404, 429, 503):
                continue
            if attempt_resp.status_code == 400 and "model" in _extract_err(attempt_resp).lower():
                continue
            # Si es 401/403 de autenticación del backend, salir del loop de modelos
            break

        if resp and resp.ok:
            break

        if backend_resp is not None:
            errors_by_backend.append(f"{backend} (HTTP {backend_resp.status_code}): {_extract_err(backend_resp)}")
            resp = backend_resp

    if not resp or not resp.ok:
        detail = " | ".join(errors_by_backend) if errors_by_backend else "Sin respuesta de Gemini."
        raise GeminiError(f"No se pudo conectar con Gemini — {detail}")

    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise GeminiError("Gemini no devolvió contenido para esta solicitud.")
    parts = candidates[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip()


def test_connection(api_key: str | None = None, model: str | None = None) -> dict[str, Any]:
    t0 = time.perf_counter()
    key, mdl = _get_credentials(api_key=api_key, model=model)
    db.set_setting("gemini_backend", "auto")

    models = list_available_models(api_key=key)
    # Si el usuario todavía tenía un modelo 2.5 deprecado o vacío, preferir el mejor modelo activo disponible
    chosen = mdl
    if models and (not chosen or chosen in ("gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash") or chosen not in models):
        chosen = models[0]

    reply = generate_text(
        "Responde en 1 frase corta y motivadora en español confirmando que estás listo para entrenar a un futuro Master de Python e IA.",
        temperature=0.7,
        api_key=key,
        model=chosen,
    )
    actual_model = db.get_setting("gemini_model", chosen)
    backend = db.get_setting("gemini_backend", "aistudio")
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "ok": True,
        "model": actual_model,
        "backend": backend,
        "latency_ms": latency_ms,
        "message": reply,
        "available_models": models[:15],
    }


def get_socratic_hint(
    exercise: dict[str, Any],
    user_code: str,
    last_error: str,
    hint_level: int,
) -> dict[str, Any]:
    level = max(1, min(3, hint_level))
    level_instructions = {
        1: "Nivel 1 (Empujón Conceptual): Haz 1-2 preguntas guía o señala el concepto clave que falta. NO escribas la solución.",
        2: "Nivel 2 (Pista Concreta): Señala exactamente qué parte de su código actual falla o qué método/estructura de Python debe aplicar, con un mini ejemplo genérico (no la solución exacta).",
        3: "Nivel 3 (Guía Paso a Paso): Da un plan numerado muy claro paso a paso de cómo implementarlo en Python para que pueda escribirlo con confianza.",
    }[level]

    system = (
        "Eres un Mentor Senior de Python e IA muy motivador, claro y directo. Hablas en español. "
        "Tu meta es que el estudiante APRENDA sin frustrarse y sin hacerle trampa dándole todo copiado."
    )
    prompt = f"""Ejercicio: {exercise['title']}
Enunciado:
{exercise['challenge_md']}

Código actual del estudiante:
```python
{user_code}
```

Último error o resultado de pruebas (si hay):
{last_error or 'Ningún error ejecutado todavía.'}

Instrucción:
{level_instructions}

Sé conciso (máximo 140 palabras), usa formato Markdown limpio y termina con una frase corta de ánimo."""

    hint = generate_text(prompt, system_instruction=system, temperature=0.4)
    return {"hint": hint, "level": level, "source": "gemini"}


def explain_error(exercise: dict[str, Any], user_code: str, error_text: str) -> dict[str, Any]:
    system = (
        "Eres un experto en debugging de Python. Explicas errores de forma amigable, clara y sin jerga innecesaria en español."
    )
    prompt = f"""El estudiante está resolviendo: {exercise['title']}

Su código:
```python
{user_code}
```

Error obtenido:
```
{error_text}
```

Responde en Markdown con 3 bloques cortos:
1. **¿Qué ocurrió?** (explicación simple del error en 2 líneas)
2. **Dónde mirar** (línea o lógica exacta que causó el fallo)
3. **Cómo corregirlo** (guía concreta sin reescribir toda la solución)"""

    explanation = generate_text(prompt, system_instruction=system, temperature=0.3)
    return {"explanation": explanation}


def review_code(exercise: dict[str, Any], user_code: str) -> dict[str, Any]:
    system = (
        "Eres un Staff Python Engineer & AI Architect. Evalúas soluciones que ya pasaron las pruebas para llevar al estudiante a nivel MASTER. "
        "Responde SIEMPRE en JSON válido en español."
    )
    prompt = f"""Evalúa esta solución del reto "{exercise['title']}":

Enunciado:
{exercise['challenge_md']}

Código del estudiante:
```python
{user_code}
```

Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta:
{{
  "score": 8,
  "verdict": "Resumen motivador de 1 frase",
  "strengths": ["punto fuerte 1", "punto fuerte 2"],
  "improvements": ["mejora Pythonic concreta 1", "mejora concreta 2"],
  "ai_engineering_tip": "Conexión práctica de 1-2 frases con sistemas reales de IA en Python",
  "master_refactor": "Versión ultra limpia y Pythonic de la función/clase (código Python puro sin backticks)"
}}

Reglas:
- `score` debe ser entero entre 1 y 10.
- Sé honesto pero motivador."""

    raw = generate_text(prompt, system_instruction=system, temperature=0.3, json_mode=True)
    parsed = _extract_json(raw)
    score = max(1, min(10, int(parsed.get("score", 7))))
    parsed["score"] = score
    return parsed


def chat_mentor(
    exercise: dict[str, Any],
    user_code: str,
    history: list[dict[str, str]],
    message: str,
) -> str:
    system = f"""Eres PyMaster Mentor, un tutor experto en Python e Ingeniería de IA conectado con Gemini.
Hablas en español, eres práctico, claro, conciso y motivador.
Contexto actual del estudiante:
- Reto: {exercise['title']} ({exercise['difficulty']})
- Conexión con IA: {exercise.get('why_ai', '')}
- Enunciado: {exercise['challenge_md']}
- Código actual en su editor:
```python
{user_code}
```
Responde de forma clara con ejemplos breves en Markdown. Si pide una pista, guíalo sin arruinar el reto a menos que pida explícitamente ver la explicación completa."""

    return generate_text(
        message,
        system_instruction=system,
        temperature=0.5,
        history=history[-10:],
    )


def get_daily_coach(stats: dict[str, Any]) -> dict[str, Any]:
    system = (
        "Eres un coach personal de aprendizaje acelerado de Python e IA. "
        "Tu usuario ya intentó aprender varias veces y quiere constancia, progreso tangible y llegar a nivel Master + IA. "
        "Habla en español, sé breve, energético y ultra concreto."
    )
    prompt = f"""Estado actual del estudiante:
- Nivel: {stats['rank']['level']} ({stats['rank']['title']}) con {stats['xp']} XP
- Racha actual: {stats['streak']} días (récord: {stats['longest_streak']})
- Meta diaria: {stats['today_xp']}/{stats['daily_goal_xp']} XP hoy
- Retos núcleo completados: {stats['completed_core']}/{stats['total_core']}
- Próximo reto recomendado: {stats['next_exercise']['title'] if stats.get('next_exercise') else 'Todos los retos núcleo completados (usar AI Dojo)'}
- Progreso por módulo: {json.dumps(stats['module_stats'], ensure_ascii=False)}

Redacta un mensaje de coaching de MÁXIMO 95 palabras en Markdown con:
1. Reconocimiento rápido de su momento actual.
2. Misión concreta de 15 minutos para HOY.
3. Un mini recordatorio de cómo esto lo acerca a dominar Python + IA."""

    advice = generate_text(prompt, system_instruction=system, temperature=0.7)
    return {"advice": advice}


def generate_custom_challenge(topic: str, difficulty: str, style: str) -> dict[str, Any]:
    """Genera un reto de Python completo con pruebas automatizadas verificadas localmente."""
    system = (
        "Eres un diseñador senior de ejercicios interactivos de Python orientados a Ingeniería de IA. "
        "Generas ejercicios 100% autocontenidos usando únicamente la biblioteca estándar de Python (o pydantic), "
        "con pruebas deterministas y rápidas. Respondes ÚNICAMENTE en JSON válido en español."
    )
    base_prompt = f"""Crea un ejercicio práctico nuevo de Python sobre el tema: "{topic}".
Nivel de dificultad: {difficulty}.
Estilo del reto: {style}.

Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta:
{{
  "title": "Título atractivo del reto",
  "summary": "Resumen en 1 línea",
  "why_ai": "Por qué este concepto es vital en Python + IA (1-2 frases)",
  "lesson_md": "Micro-lección práctica en Markdown (máx 140 palabras) con 1 mini ejemplo en bloque python",
  "challenge_md": "Especificación exacta y sin ambigüedades de la función o clase a implementar, con nombres exactos, tipos y casos borde",
  "starter_code": "Código inicial en Python con firma exacta, docstring y un bloque if __name__ == '__main__': de prueba",
  "solution_code": "Solución completa, limpia y 100% funcional en Python 3.12+",
  "fallback_hints": ["Pista nivel 1", "Pista nivel 2", "Pista nivel 3"],
  "tests": [
    {{
      "name": "Nombre corto del test 1",
      "description": "Qué valida este test",
      "code": "Código Python con assertions usando directamente las funciones/clases definidas (sin imports del archivo)"
    }},
    {{
      "name": "Nombre corto del test 2",
      "description": "Qué valida este test",
      "code": "Código Python con assertions para otro caso o caso borde"
    }},
    {{
      "name": "Nombre corto del test 3",
      "description": "Qué valida este test",
      "code": "Código Python con assertions para casos borde o validación de errores"
    }}
  ]
}}

REGLAS CRÍTICAS:
- NO hagas llamadas a red ni leas archivos externos en solution_code o tests.
- Cada test `code` se ejecuta en el mismo namespace que `solution_code`, así que puede llamar directamente a las funciones/clases definidas.
- Asegúrate de que `solution_code` pasa el 100% de las assertions de `tests`."""

    last_err = ""
    for attempt in range(2):
        prompt = base_prompt
        if attempt == 1 and last_err:
            prompt += f"\n\nNOTA IMPORTANTE: Tu intento anterior falló al ejecutar sus propias pruebas con este error:\n{last_err}\nCorrige `solution_code` y `tests` para que pasen al 100%."

        raw = generate_text(prompt, system_instruction=system, temperature=0.5, json_mode=True)
        payload = _extract_json(raw)

        tests = payload.get("tests") or []
        sol = payload.get("solution_code", "")
        if not tests or not sol:
            last_err = "Faltó solution_code o tests en el JSON."
            continue

        report = run_exercise_tests(sol, tests, timeout=6)
        if report["all_passed"]:
            xp_map = {
                "Intermedio": 80,
                "Avanzado": 110,
                "Master": 140,
                "Python + IA": 150,
            }
            challenge = {
                "id": f"custom_{uuid.uuid4().hex[:8]}",
                "module_id": "ai_dojo",
                "order": 999,
                "topic": topic,
                "style": style,
                "title": payload["title"],
                "difficulty": difficulty,
                "xp": xp_map.get(difficulty, 110),
                "estimated_minutes": 12,
                "summary": payload.get("summary", ""),
                "why_ai": payload.get("why_ai", ""),
                "lesson_md": payload.get("lesson_md", ""),
                "challenge_md": payload.get("challenge_md", ""),
                "starter_code": payload.get("starter_code", ""),
                "solution_code": sol,
                "fallback_hints": payload.get("fallback_hints", [])[:3],
                "tests": tests,
                "is_custom": True,
            }
            db.save_custom_challenge(challenge)
            return challenge

        last_err = report.get("compile_error") or json.dumps(report.get("tests", []), ensure_ascii=False)

    raise GeminiError(
        "Gemini generó un reto pero sus pruebas automáticas no pasaron la autoverificación. Intenta generarlo de nuevo."
    )
