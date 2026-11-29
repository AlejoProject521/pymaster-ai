# 📱 Guía Paso a Paso: Usar PyMaster AI en tu Celular y Tablet (Sin Depender de tu PC)

Con esta configuración tendrás **PyMaster AI** funcionando 24/7 en la nube (gratis) e instalada como una **App con ícono propio (PWA)** en tu celular Android, iPhone o tablet.

---

## Paso 1: Subir tu proyecto a GitHub (si aún no lo has hecho)

Abre **PowerShell** en la carpeta del proyecto (`C:\Users\Alejandro Salgado\Documents\Antigravity\Python`) y ejecuta:

```powershell
git push -u origin main
```

> 🔒 **Seguridad garantizada:** `.gitignore` excluye automáticamente tu archivo `.env` local (donde está tu `GEMINI_API_KEY`) y tu base `pymaster.db`, así que tu clave privada nunca se sube a GitHub.

---

## Paso 2: Publicar gratis en Render.com (3 minutos)

1. Crea una cuenta gratuita en **[render.com](https://render.com)** entrando con tu cuenta de **GitHub** (`AlejoProject521`).
2. En el panel de Render, haz clic en **New +** → **Web Service**.
3. Selecciona tu repositorio **`AlejoProject521/pymaster-ai`** y pulsa **Connect**.
4. Configura estos campos exactos:
   - **Name:** `pymaster-ai` (o el nombre que prefieras).
   - **Language / Runtime:** `Python 3`.
   - **Branch:** `main`.
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python app.py --host 0.0.0.0 --port $PORT --no-browser`
   - **Instance Type:** **Free** ($0/mes).
5. Baja hasta **Environment Variables** y agrega estas **3 variables**:
   - `GEMINI_API_KEY` → pega tu clave de Gemini (`AQ.Ab8...`).
   - `GEMINI_MODEL` → `gemini-2.5-flash`
   - `APP_ACCESS_PIN` → inventa un PIN o contraseña privada (ej. `4829` o una clave que recuerdes). **Esto protege tu app en internet para que solo tú puedas entrar y usar tu API de Gemini.**
6. Haz clic en **Create Web Service** y espera ~2 minutos hasta que aparezca **Live** en verde.
7. Render te dará tu enlace permanente, por ejemplo: `https://pymaster-ai.onrender.com`.

---

## Paso 3: Instalarla como App en tu Celular o Tablet (PWA)

### En Android (Chrome / Edge):
1. Abre tu enlace `https://pymaster-ai.onrender.com` en **Chrome**.
2. Ingresa tu **PIN** (queda recordado por 30 días en ese dispositivo).
3. Pulsa el botón **📲 Instalar** en la barra superior (o menú **⋮ → Añadir a pantalla de inicio / Instalar aplicación**).
4. ¡Listo! Ya aparecerá el ícono de **PyMaster AI** junto a tus demás apps, a pantalla completa y con barra táctil de símbolos Python (`Tab`, `:`, `()`, `[]`, `{}`).

### En iPhone o iPad (Safari):
1. Abre tu enlace en **Safari**.
2. Toca el botón **Compartir** (cuadrado con flecha hacia arriba) → **Agregar a inicio** (*Add to Home Screen*) → **Agregar**.
3. Ábrela desde el ícono nuevo en tu pantalla de inicio.

---

## 💡 Consejos Importantes del Plan Gratuito de Render

- **Primer despertar (~30 seg):** En el plan gratis de Render, si no usas la app durante 15 minutos, el servidor entra en reposo y tarda ~25–35 segundos en despertar la próxima vez que la abres. Luego funciona rapidísimo.
- **Respaldo de progreso:** En el plan gratuito de Render el disco se reinicia cuando redespliegas una nueva versión. Para nunca perder tu XP, rachas e insignias, entra de vez en cuando a **⚙️ Configuración → 📥 Exportar Respaldo (.json)** y guárdalo en tu celular o Google Drive (lo restauras en 1 clic con **📤 Restaurar Respaldo**).
