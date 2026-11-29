# 🐍 PyMaster AI — De Python Intermedio a Master + IA con Gemini

Aplicación web local, práctica y gamificada diseñada para llevarte desde **Python Intermedio** (funciones, POO, SQL) hasta **Nivel Master e Ingeniería de IA con Google Gemini**, sin depender de maratones de videos.

## 🚀 Cómo iniciar la aplicación

1. Haz doble clic en **`Iniciar_PyMaster.bat`** (o ejecuta en terminal):
   ```powershell
   python app.py
   ```
2. Se abrirá automáticamente en tu navegador en **`http://127.0.0.1:8765`**.
3. Para activar todas las funciones de **Gemini AI** (Mentor Socrático, Code Review Master, AI Dojo generador de retos y Laboratorio Python + IA en vivo):
   - Obtén una clave gratuita en [Google AI Studio](https://aistudio.google.com/apikey).
   - Ve a la pestaña **⚙️ Configuración**, pega tu `GEMINI_API_KEY` y pulsa **⚡ Probar Conexión y Detectar Modelos**.

## 🎯 Qué incluye

- **🗺️ Ruta Master (5 Módulos · 20 Retos Prácticos):**
  1. *Funciones & Modularidad Pro* (`*args/**kwargs`, Type Hints, Comprehensions, Decoradores).
  2. *POO & Arquitectura Limpia* (`@property`, Herencia & `__dunder__`, `@dataclass`, Context Managers).
  3. *Python Nivel Master* (Generadores `yield`, `collections`/JSON, SQLite seguro, Patrón Registry).
  4. *Datos, APIs & Asincronía* (Pydantic, Exponential Backoff, `asyncio`, Métricas de evaluación IA).
  5. *Python + IA con Gemini* (Extractor JSON para LLMs, Similitud Coseno/Embeddings, Mini-RAG, Loop de Agente Autónomo).
- **💻 Arena de Código:** Editor Python con resaltado de sintaxis, ejecución local en tiempo real y pruebas unitarias automatizadas.
- **🤖 Mentor Gemini Integrado:** Pistas Socráticas en 3 niveles, Explicador de Errores, Code Review Nivel Master (+25 XP extra) y Chat contextual.
- **🥋 AI Dojo Infinito:** Pide a Gemini un reto sobre cualquier tema de Python/IA; la app genera el ejercicio y autoverifica sus pruebas antes de entregártelo.
- **🧪 Laboratorio en Vivo Python + Gemini:** 4 plantillas listas para ejecutar scripts reales contra Gemini (llamada directa, Pydantic JSON, Mini-RAG y Agente con Herramientas).
- **🔥 Progreso y Motivación:** XP, 10 rangos de nivel, racha diaria, mapa de calor de 28 días, meta diaria y 11 insignias desbloqueables guardadas en SQLite (`pymaster.db`).
