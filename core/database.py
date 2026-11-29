"""Persistencia SQLite para progreso, XP, rachas, insignias, retos IA y configuración."""

from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterator

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = Path(os.environ.get("PYMASTER_DB_PATH", str(BASE_DIR / "pymaster.db")))
ENV_PATH = BASE_DIR / ".env"


def _resolve_writable_db_path() -> Path:
    """Usa pymaster.db en la ruta configurada; si el sistema bloquea escrituras, usa carpeta local de usuario."""
    global DB_PATH
    try:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(DB_PATH))
        conn.close()
        return DB_PATH
    except (sqlite3.OperationalError, OSError):
        fallback_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "PyMasterAI"
        fallback_dir.mkdir(parents=True, exist_ok=True)
        DB_PATH = fallback_dir / "pymaster.db"
        return DB_PATH

RANKS = [
    (0, 1, "Explorador Intermedio", "🌱"),
    (150, 2, "Constructor de Funciones", "⚡"),
    (350, 3, "Arquitecto POO", "🏛️"),
    (600, 4, "Artesano Pythonic", "🐍"),
    (900, 5, "Ingeniero de Datos & APIs", "🔌"),
    (1300, 6, "Especialista Async", "🚀"),
    (1750, 7, "Master Python", "👑"),
    (2250, 8, "Constructor de RAG", "🧠"),
    (2800, 9, "Arquitecto de Agentes IA", "🤖"),
    (3500, 10, "AI Master con Python", "💎"),
]

BADGE_CATALOG: dict[str, dict[str, str]] = {
    "first_blood": {
        "name": "Primer Reto Superado",
        "desc": "Completaste tu primer ejercicio práctico con pruebas aprobadas.",
        "icon": "🎯",
    },
    "no_hints": {
        "name": "Mente Propia",
        "desc": "Resolviste un reto sin solicitar ninguna pista.",
        "icon": "🧩",
    },
    "streak_3": {
        "name": "Racha de 3 Días",
        "desc": "Practicaste Python 3 días consecutivos.",
        "icon": "🔥",
    },
    "streak_7": {
        "name": "Imparable (7 Días)",
        "desc": "Mantuviste una racha de 7 días aprendiendo.",
        "icon": "⚡",
    },
    "module_1": {
        "name": "Maestro de Funciones",
        "desc": "Completaste todo el Módulo 1: Funciones & Modularidad Pro.",
        "icon": "🛠️",
    },
    "module_2": {
        "name": "Arquitecto POO",
        "desc": "Completaste todo el Módulo 2: POO & Arquitectura Limpia.",
        "icon": "🏛️",
    },
    "module_3": {
        "name": "Pythonic Master",
        "desc": "Completaste todo el Módulo 3: Python Nivel Master.",
        "icon": "🐍",
    },
    "module_4": {
        "name": "Domador de APIs & Async",
        "desc": "Completaste todo el Módulo 4: Datos, APIs & Asincronía.",
        "icon": "🌐",
    },
    "module_5": {
        "name": "Ingeniero Python + IA",
        "desc": "Completaste todo el Módulo 5: Python + IA con Gemini.",
        "icon": "🤖",
    },
    "ai_dojo": {
        "name": "Guerrero del AI Dojo",
        "desc": "Superaste un reto dinámico generado por Gemini AI.",
        "icon": "🥋",
    },
    "clean_code": {
        "name": "Código Nivel Master",
        "desc": "Obtuviste 8/10 o más en un Code Review de Gemini.",
        "icon": "✨",
    },
}


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    _resolve_writable_db_path()
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS user_stats (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                xp INTEGER NOT NULL DEFAULT 0,
                current_streak INTEGER NOT NULL DEFAULT 0,
                longest_streak INTEGER NOT NULL DEFAULT 0,
                last_active_date TEXT DEFAULT NULL,
                daily_goal_xp INTEGER NOT NULL DEFAULT 100
            );

            INSERT OR IGNORE INTO user_stats (id, xp, current_streak, longest_streak, daily_goal_xp)
            VALUES (1, 0, 0, 0, 100);

            CREATE TABLE IF NOT EXISTS exercise_progress (
                exercise_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'not_started',
                saved_code TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                hints_used INTEGER NOT NULL DEFAULT 0,
                best_review_score INTEGER DEFAULT NULL,
                review_bonus_awarded INTEGER NOT NULL DEFAULT 0,
                completed_at TEXT DEFAULT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS daily_activity (
                activity_date TEXT PRIMARY KEY,
                xp_earned INTEGER NOT NULL DEFAULT 0,
                exercises_solved INTEGER NOT NULL DEFAULT 0,
                code_runs INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS badges (
                badge_id TEXT PRIMARY KEY,
                unlocked_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS custom_challenges (
                id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                style TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exercise_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )

    # Seed settings from .env or environment if not present in DB
    env_key = _read_env_key("GEMINI_API_KEY")
    if env_key and not get_setting("gemini_api_key"):
        set_setting("gemini_api_key", env_key)
    env_model = _read_env_key("GEMINI_MODEL")
    if not get_setting("gemini_model"):
        set_setting("gemini_model", env_model or "gemini-3.8-flash")


def _read_env_key(key_name: str) -> str:
    val = os.environ.get(key_name, "").strip()
    if val:
        return val
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip() == key_name:
                return v.strip().strip('"').strip("'")
    return ""


def _write_env_file(api_key: str, model: str) -> None:
    lines = [
        "# Configuración local de PyMaster AI (no compartir esta clave)",
        f"GEMINI_API_KEY={api_key}",
        f"GEMINI_MODEL={model}",
    ]
    try:
        ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError:
        # Si Windows bloquea escritura en Documentos, los ajustes igual persisten en SQLite (DB_PATH)
        pass


def get_setting(key: str, default: str = "") -> str:
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default


def set_setting(key: str, value: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )


def save_gemini_config(api_key: str | None, model: str | None, daily_goal_xp: int | None = None) -> None:
    if api_key is not None:
        set_setting("gemini_api_key", api_key.strip())
    if model is not None and model.strip():
        set_setting("gemini_model", model.strip())
    if daily_goal_xp is not None:
        clamped = max(25, min(1000, int(daily_goal_xp)))
        with get_conn() as conn:
            conn.execute("UPDATE user_stats SET daily_goal_xp = ? WHERE id = 1", (clamped,))

    current_key = get_setting("gemini_api_key")
    current_model = get_setting("gemini_model", "gemini-3.8-flash")
    _write_env_file(current_key, current_model)


def get_rank_info(xp: int) -> dict[str, Any]:
    current = RANKS[0]
    next_rank = None
    for idx, r in enumerate(RANKS):
        if xp >= r[0]:
            current = r
            next_rank = RANKS[idx + 1] if idx + 1 < len(RANKS) else None
    min_xp, level, title, icon = current
    if next_rank:
        span = next_rank[0] - min_xp
        pct = min(100, int(((xp - min_xp) / span) * 100)) if span > 0 else 100
        xp_to_next = max(0, next_rank[0] - xp)
        next_title = next_rank[2]
    else:
        pct = 100
        xp_to_next = 0
        next_title = "Nivel Máximo Alcanzado"
    return {
        "level": level,
        "title": title,
        "icon": icon,
        "xp": xp,
        "next_level_xp": next_rank[0] if next_rank else xp,
        "xp_to_next": xp_to_next,
        "next_title": next_title,
        "progress_pct": pct,
    }


def _touch_streak(conn: sqlite3.Connection) -> list[str]:
    today_str = date.today().isoformat()
    row = conn.execute(
        "SELECT current_streak, longest_streak, last_active_date FROM user_stats WHERE id = 1"
    ).fetchone()
    current_streak = row["current_streak"]
    longest_streak = row["longest_streak"]
    last_active = row["last_active_date"]

    if last_active == today_str:
        pass
    elif last_active == (date.today() - timedelta(days=1)).isoformat():
        current_streak += 1
    else:
        current_streak = 1

    longest_streak = max(longest_streak, current_streak)
    conn.execute(
        "UPDATE user_stats SET current_streak = ?, longest_streak = ?, last_active_date = ? WHERE id = 1",
        (current_streak, longest_streak, today_str),
    )

    new_badges: list[str] = []
    if current_streak >= 3 and _unlock_badge(conn, "streak_3"):
        new_badges.append("streak_3")
    if current_streak >= 7 and _unlock_badge(conn, "streak_7"):
        new_badges.append("streak_7")
    return new_badges


def _unlock_badge(conn: sqlite3.Connection, badge_id: str) -> bool:
    if badge_id not in BADGE_CATALOG:
        return False
    cur = conn.execute(
        "INSERT OR IGNORE INTO badges (badge_id, unlocked_at) VALUES (?, ?)",
        (badge_id, datetime.now().isoformat(timespec="seconds")),
    )
    return cur.rowcount > 0


def record_code_run(exercise_id: str, code: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    today_str = date.today().isoformat()
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO exercise_progress (exercise_id, status, saved_code, attempts, updated_at)
            VALUES (?, 'in_progress', ?, 1, ?)
            ON CONFLICT(exercise_id) DO UPDATE SET
                saved_code = excluded.saved_code,
                attempts = exercise_progress.attempts + 1,
                status = CASE WHEN exercise_progress.status = 'completed' THEN 'completed' ELSE 'in_progress' END,
                updated_at = excluded.updated_at
            """,
            (exercise_id, code, now),
        )
        conn.execute(
            """
            INSERT INTO daily_activity (activity_date, code_runs) VALUES (?, 1)
            ON CONFLICT(activity_date) DO UPDATE SET code_runs = daily_activity.code_runs + 1
            """,
            (today_str,),
        )
        _touch_streak(conn)


def save_code_draft(exercise_id: str, code: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO exercise_progress (exercise_id, status, saved_code, updated_at)
            VALUES (?, 'in_progress', ?, ?)
            ON CONFLICT(exercise_id) DO UPDATE SET
                saved_code = excluded.saved_code,
                updated_at = excluded.updated_at
            """,
            (exercise_id, code, now),
        )


def increment_hint_usage(exercise_id: str) -> int:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO exercise_progress (exercise_id, status, hints_used, updated_at)
            VALUES (?, 'in_progress', 1, ?)
            ON CONFLICT(exercise_id) DO UPDATE SET
                hints_used = exercise_progress.hints_used + 1,
                updated_at = excluded.updated_at
            """,
            (exercise_id, now),
        )
        row = conn.execute(
            "SELECT hints_used FROM exercise_progress WHERE exercise_id = ?", (exercise_id,)
        ).fetchone()
        return int(row["hints_used"]) if row else 1


def record_exercise_completed(
    exercise_id: str,
    code: str,
    xp_reward: int,
    module_exercise_ids: dict[str, list[str]],
    is_custom: bool = False,
) -> dict[str, Any]:
    now = datetime.now().isoformat(timespec="seconds")
    today_str = date.today().isoformat()
    new_badges: list[str] = []
    xp_gained = 0

    with get_conn() as conn:
        existing = conn.execute(
            "SELECT status, hints_used FROM exercise_progress WHERE exercise_id = ?",
            (exercise_id,),
        ).fetchone()

        already_completed = bool(existing and existing["status"] == "completed")
        hints_used = int(existing["hints_used"]) if existing else 0

        if not already_completed:
            xp_gained = xp_reward
            conn.execute(
                """
                INSERT INTO exercise_progress (exercise_id, status, saved_code, attempts, completed_at, updated_at)
                VALUES (?, 'completed', ?, 1, ?, ?)
                ON CONFLICT(exercise_id) DO UPDATE SET
                    status = 'completed',
                    saved_code = excluded.saved_code,
                    attempts = exercise_progress.attempts + 1,
                    completed_at = COALESCE(exercise_progress.completed_at, excluded.completed_at),
                    updated_at = excluded.updated_at
                """,
                (exercise_id, code, now, now),
            )
            conn.execute("UPDATE user_stats SET xp = xp + ? WHERE id = 1", (xp_gained,))
            conn.execute(
                """
                INSERT INTO daily_activity (activity_date, xp_earned, exercises_solved, code_runs)
                VALUES (?, ?, 1, 1)
                ON CONFLICT(activity_date) DO UPDATE SET
                    xp_earned = daily_activity.xp_earned + excluded.xp_earned,
                    exercises_solved = daily_activity.exercises_solved + 1,
                    code_runs = daily_activity.code_runs + 1
                """,
                (today_str, xp_gained),
            )
        else:
            conn.execute(
                "UPDATE exercise_progress SET saved_code = ?, updated_at = ? WHERE exercise_id = ?",
                (code, now, exercise_id),
            )

        new_badges.extend(_touch_streak(conn))

        if _unlock_badge(conn, "first_blood"):
            new_badges.append("first_blood")
        if hints_used == 0 and _unlock_badge(conn, "no_hints"):
            new_badges.append("no_hints")
        if is_custom and _unlock_badge(conn, "ai_dojo"):
            new_badges.append("ai_dojo")

        # Check module completion badges
        completed_ids = {
            r["exercise_id"]
            for r in conn.execute("SELECT exercise_id FROM exercise_progress WHERE status = 'completed'").fetchall()
        }
        for mod_id, ex_ids in module_exercise_ids.items():
            if ex_ids and all(eid in completed_ids for eid in ex_ids):
                if _unlock_badge(conn, mod_id):
                    new_badges.append(mod_id)

        total_xp = conn.execute("SELECT xp FROM user_stats WHERE id = 1").fetchone()["xp"]

    return {
        "already_completed": already_completed,
        "xp_gained": xp_gained,
        "total_xp": total_xp,
        "rank": get_rank_info(total_xp),
        "new_badges": [
            {"id": b, **BADGE_CATALOG[b]} for b in new_badges if b in BADGE_CATALOG
        ],
    }


def record_review_score(exercise_id: str, score: int) -> dict[str, Any]:
    now = datetime.now().isoformat(timespec="seconds")
    today_str = date.today().isoformat()
    bonus_xp = 0
    new_badges: list[str] = []

    with get_conn() as conn:
        row = conn.execute(
            "SELECT best_review_score, review_bonus_awarded FROM exercise_progress WHERE exercise_id = ?",
            (exercise_id,),
        ).fetchone()
        best = max(score, int(row["best_review_score"])) if row and row["best_review_score"] is not None else score
        awarded = bool(row and row["review_bonus_awarded"])

        if score >= 8 and not awarded:
            bonus_xp = 25
            conn.execute("UPDATE user_stats SET xp = xp + ? WHERE id = 1", (bonus_xp,))
            conn.execute(
                """
                INSERT INTO daily_activity (activity_date, xp_earned) VALUES (?, ?)
                ON CONFLICT(activity_date) DO UPDATE SET xp_earned = daily_activity.xp_earned + excluded.xp_earned
                """,
                (today_str, bonus_xp),
            )
            if _unlock_badge(conn, "clean_code"):
                new_badges.append("clean_code")

        conn.execute(
            """
            INSERT INTO exercise_progress (exercise_id, best_review_score, review_bonus_awarded, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(exercise_id) DO UPDATE SET
                best_review_score = ?,
                review_bonus_awarded = CASE WHEN ? > 0 THEN 1 ELSE exercise_progress.review_bonus_awarded END,
                updated_at = excluded.updated_at
            """,
            (exercise_id, best, 1 if bonus_xp > 0 else 0, now, best, bonus_xp),
        )

    return {
        "bonus_xp": bonus_xp,
        "new_badges": [{"id": b, **BADGE_CATALOG[b]} for b in new_badges],
    }


def get_all_progress() -> dict[str, dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM exercise_progress").fetchall()
        return {r["exercise_id"]: dict(r) for r in rows}


def get_dashboard_stats(modules: list[dict[str, Any]], exercises: list[dict[str, Any]]) -> dict[str, Any]:
    with get_conn() as conn:
        stats = dict(conn.execute("SELECT * FROM user_stats WHERE id = 1").fetchone())
        progress_rows = {
            r["exercise_id"]: dict(r)
            for r in conn.execute("SELECT * FROM exercise_progress").fetchall()
        }
        unlocked_badges = {
            r["badge_id"]: r["unlocked_at"]
            for r in conn.execute("SELECT badge_id, unlocked_at FROM badges").fetchall()
        }
        # Last 28 days activity
        today = date.today()
        start = today - timedelta(days=27)
        act_rows = {
            r["activity_date"]: dict(r)
            for r in conn.execute(
                "SELECT * FROM daily_activity WHERE activity_date >= ?", (start.isoformat(),)
            ).fetchall()
        }
        custom_count = conn.execute("SELECT COUNT(*) AS c FROM custom_challenges").fetchone()["c"]

    # Check if streak expired (neither today nor yesterday active)
    last_active = stats.get("last_active_date")
    today_iso = today.isoformat()
    yesterday_iso = (today - timedelta(days=1)).isoformat()
    display_streak = stats["current_streak"] if last_active in (today_iso, yesterday_iso) else 0

    heatmap = []
    for offset in range(27, -1, -1):
        d = (today - timedelta(days=offset)).isoformat()
        info = act_rows.get(d, {"xp_earned": 0, "exercises_solved": 0, "code_runs": 0})
        heatmap.append(
            {
                "date": d,
                "xp": info["xp_earned"],
                "solved": info["exercises_solved"],
                "runs": info["code_runs"],
            }
        )

    today_activity = act_rows.get(today_iso, {"xp_earned": 0, "exercises_solved": 0, "code_runs": 0})

    # Module mastery breakdown
    module_stats = []
    total_core = len(exercises)
    completed_core = 0
    for mod in modules:
        mod_exs = [e for e in exercises if e["module_id"] == mod["id"]]
        solved = sum(
            1 for e in mod_exs if progress_rows.get(e["id"], {}).get("status") == "completed"
        )
        completed_core += solved
        pct = int((solved / len(mod_exs)) * 100) if mod_exs else 0
        module_stats.append(
            {
                "id": mod["id"],
                "title": mod["title"],
                "icon": mod["icon"],
                "color": mod["color"],
                "solved": solved,
                "total": len(mod_exs),
                "pct": pct,
            }
        )

    badges_list = []
    for bid, meta in BADGE_CATALOG.items():
        badges_list.append(
            {
                "id": bid,
                "name": meta["name"],
                "desc": meta["desc"],
                "icon": meta["icon"],
                "unlocked": bid in unlocked_badges,
                "unlocked_at": unlocked_badges.get(bid),
            }
        )

    # Recommend next unsolved core exercise
    next_exercise = None
    for ex in exercises:
        if progress_rows.get(ex["id"], {}).get("status") != "completed":
            next_exercise = {
                "id": ex["id"],
                "title": ex["title"],
                "module_id": ex["module_id"],
                "difficulty": ex["difficulty"],
                "xp": ex["xp"],
                "summary": ex["summary"],
            }
            break

    custom_solved = sum(
        1
        for eid, p in progress_rows.items()
        if eid.startswith("custom_") and p.get("status") == "completed"
    )

    return {
        "xp": stats["xp"],
        "rank": get_rank_info(stats["xp"]),
        "streak": display_streak,
        "longest_streak": stats["longest_streak"],
        "daily_goal_xp": stats["daily_goal_xp"],
        "today_xp": today_activity["xp_earned"],
        "today_solved": today_activity["exercises_solved"],
        "completed_core": completed_core,
        "total_core": total_core,
        "custom_total": custom_count,
        "custom_solved": custom_solved,
        "module_stats": module_stats,
        "badges": badges_list,
        "heatmap": heatmap,
        "next_exercise": next_exercise,
        "gemini_configured": bool(get_setting("gemini_api_key")),
        "gemini_model": get_setting("gemini_model", "gemini-3.8-flash"),
    }


def save_custom_challenge(challenge: dict[str, Any]) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO custom_challenges (id, topic, difficulty, style, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                challenge["id"],
                challenge.get("topic", "Python"),
                challenge.get("difficulty", "Avanzado"),
                challenge.get("style", "Práctico"),
                json.dumps(challenge, ensure_ascii=False),
                now,
            ),
        )


def list_custom_challenges() -> list[dict[str, Any]]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT payload_json, created_at FROM custom_challenges ORDER BY created_at DESC"
        ).fetchall()
    result = []
    for r in rows:
        item = json.loads(r["payload_json"])
        item["created_at"] = r["created_at"]
        result.append(item)
    return result


def get_custom_challenge(challenge_id: str) -> dict[str, Any] | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT payload_json FROM custom_challenges WHERE id = ?", (challenge_id,)
        ).fetchone()
    return json.loads(row["payload_json"]) if row else None


def save_chat_message(exercise_id: str, role: str, content: str) -> None:
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_history (exercise_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (exercise_id, role, content, now),
        )


def get_chat_history(exercise_id: str, limit: int = 20) -> list[dict[str, str]]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT role, content, created_at FROM chat_history
            WHERE exercise_id = ?
            ORDER BY id DESC LIMIT ?
            """,
            (exercise_id, limit),
        ).fetchall()
    return [dict(r) for r in reversed(rows)]


def clear_chat_history(exercise_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM chat_history WHERE exercise_id = ?", (exercise_id,))


def reset_progress() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            DELETE FROM exercise_progress;
            DELETE FROM daily_activity;
            DELETE FROM badges;
            DELETE FROM chat_history;
            UPDATE user_stats SET xp = 0, current_streak = 0, longest_streak = 0, last_active_date = NULL WHERE id = 1;
            """
        )
def export_backup() -> dict[str, Any]:
    """Exporta progreso, XP, rachas, insignias y retos del AI Dojo en JSON (sin API keys)."""
    with get_conn() as conn:
        stats = dict(conn.execute("SELECT * FROM user_stats WHERE id = 1").fetchone())
        progress = [dict(r) for r in conn.execute("SELECT * FROM exercise_progress").fetchall()]
        activity = [dict(r) for r in conn.execute("SELECT * FROM daily_activity").fetchall()]
        badges = [dict(r) for r in conn.execute("SELECT * FROM badges").fetchall()]
        custom = [dict(r) for r in conn.execute("SELECT * FROM custom_challenges").fetchall()]
    return {
        "version": 1,
        "exported_at": datetime.now().isoformat(timespec="seconds"),
        "user_stats": stats,
        "exercise_progress": progress,
        "daily_activity": activity,
        "badges": badges,
        "custom_challenges": custom,
    }


def import_backup(data: dict[str, Any]) -> None:
    """Restaura un respaldo JSON exportado previamente."""
    if not isinstance(data, dict) or "user_stats" not in data:
        raise ValueError("Archivo de respaldo JSON inválido.")

    us = data["user_stats"]
    with get_conn() as conn:
        conn.execute(
            """
            UPDATE user_stats
            SET xp = ?, current_streak = ?, longest_streak = ?, last_active_date = ?, daily_goal_xp = ?
            WHERE id = 1
            """,
            (
                int(us.get("xp", 0)),
                int(us.get("current_streak", 0)),
                int(us.get("longest_streak", 0)),
                us.get("last_active_date"),
                int(us.get("daily_goal_xp", 100)),
            ),
        )
        for p in data.get("exercise_progress", []):
            conn.execute(
                """
                INSERT OR REPLACE INTO exercise_progress
                (exercise_id, status, saved_code, attempts, hints_used, best_review_score, review_bonus_awarded, completed_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    p["exercise_id"],
                    p.get("status", "in_progress"),
                    p.get("saved_code"),
                    int(p.get("attempts", 0)),
                    int(p.get("hints_used", 0)),
                    p.get("best_review_score"),
                    int(p.get("review_bonus_awarded", 0)),
                    p.get("completed_at"),
                    p.get("updated_at") or datetime.now().isoformat(timespec="seconds"),
                ),
            )
        for a in data.get("daily_activity", []):
            conn.execute(
                """
                INSERT OR REPLACE INTO daily_activity (activity_date, xp_earned, exercises_solved, code_runs)
                VALUES (?, ?, ?, ?)
                """,
                (
                    a["activity_date"],
                    int(a.get("xp_earned", 0)),
                    int(a.get("exercises_solved", 0)),
                    int(a.get("code_runs", 0)),
                ),
            )
        for b in data.get("badges", []):
            conn.execute(
                "INSERT OR IGNORE INTO badges (badge_id, unlocked_at) VALUES (?, ?)",
                (b["badge_id"], b.get("unlocked_at") or datetime.now().isoformat(timespec="seconds")),
            )
        for c in data.get("custom_challenges", []):
            conn.execute(
                """
                INSERT OR IGNORE INTO custom_challenges (id, topic, difficulty, style, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    c["id"],
                    c.get("topic", "Python"),
                    c.get("difficulty", "Avanzado"),
                    c.get("style", "Práctico"),
                    c["payload_json"],
                    c.get("created_at") or datetime.now().isoformat(timespec="seconds"),
                ),
            )
