/**
 * PyMaster AI — Controlador Principal SPA
 */

const state = {
  modules: [],
  exercises: [],
  customChallenges: [],
  labTemplates: [],
  stats: null,
  roadmapFilter: "all",
  currentExercise: null,
  lastErrorText: "",
  arenaEditor: null,
  labEditor: null,
  saveTimer: null,
  activeLabTplId: null,
};

// ==================== API HELPER ====================
async function api(path, method = "GET", body = null) {
  const opts = {
    method,
    headers: { "Content-Type": "application/json" },
  };
  if (body !== null) opts.body = JSON.stringify(body);
  const res = await fetch(path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.error || `Error HTTP ${res.status}`);
  }
  return data;
}

// ==================== SAFE MARKDOWN RENDERER ====================
function renderMarkdown(md) {
  if (!md) return "";
  const codeBlocks = [];
  let text = md.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length;
    const content =
      lang.toLowerCase() === "python" || lang.toLowerCase() === "py"
        ? window.highlightPython(code.trimEnd())
        : window.escapeHtml(code.trimEnd());
    codeBlocks.push(`<pre><code>${content}</code></pre>`);
    return `@@CODEBLOCK_${idx}@@`;
  });

  text = window.escapeHtml(text);

  // Inline code
  text = text.replace(/`([^`\n]+)`/g, "<code>$1</code>");
  // Bold & Italic
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*([^*\n]+)\*/g, "<em>$1</em>");

  const lines = text.split("\n");
  let html = "";
  let inUl = false;
  let inOl = false;

  const closeLists = () => {
    if (inUl) { html += "</ul>"; inUl = false; }
    if (inOl) { html += "</ol>"; inOl = false; }
  };

  for (const rawLine of lines) {
    const line = rawLine.trim();
    if (!line) {
      closeLists();
      continue;
    }
    if (line.startsWith("@@CODEBLOCK_")) {
      closeLists();
      html += line;
      continue;
    }
    if (line.startsWith("### ")) {
      closeLists();
      html += `<h3>${line.slice(4)}</h3>`;
      continue;
    }
    if (line.startsWith("## ")) {
      closeLists();
      html += `<h3>${line.slice(3)}</h3>`;
      continue;
    }
    const ulMatch = line.match(/^[-*]\s+(.+)/);
    if (ulMatch) {
      if (inOl) { html += "</ol>"; inOl = false; }
      if (!inUl) { html += "<ul>"; inUl = true; }
      html += `<li>${ulMatch[1]}</li>`;
      continue;
    }
    const olMatch = line.match(/^\d+\.\s+(.+)/);
    if (olMatch) {
      if (inUl) { html += "</ul>"; inUl = false; }
      if (!inOl) { html += "<ol>"; inOl = true; }
      html += `<li>${olMatch[1]}</li>`;
      continue;
    }
    closeLists();
    html += `<p>${line}</p>`;
  }
  closeLists();

  codeBlocks.forEach((block, i) => {
    html = html.replace(`@@CODEBLOCK_${i}@@`, block);
  });
  return html;
}

// ==================== TOASTS & CONFETTI ====================
function showToast(message, type = "ok") {
  const container = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.25s";
    setTimeout(() => el.remove(), 260);
  }, 3200);
}

function launchConfetti() {
  const canvas = document.getElementById("confettiCanvas");
  const ctx = canvas.getContext("2d");
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
  const colors = ["#6366f1", "#10b981", "#06b6d4", "#f59e0b", "#ec4899", "#a855f7"];
  const pieces = Array.from({ length: 90 }, () => ({
    x: canvas.width / 2 + (Math.random() - 0.5) * 260,
    y: canvas.height * 0.42,
    vx: (Math.random() - 0.5) * 14,
    vy: -Math.random() * 13 - 4,
    size: Math.random() * 7 + 4,
    color: colors[Math.floor(Math.random() * colors.length)],
    rot: Math.random() * Math.PI,
    vrot: (Math.random() - 0.5) * 0.25,
    life: 95,
  }));

  function frame() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    let alive = false;
    for (const p of pieces) {
      if (p.life <= 0) continue;
      alive = true;
      p.x += p.vx;
      p.y += p.vy;
      p.vy += 0.32;
      p.rot += p.vrot;
      p.life -= 1;
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = Math.min(1, p.life / 30);
      ctx.fillStyle = p.color;
      ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.65);
      ctx.restore();
    }
    if (alive) requestAnimationFrame(frame);
    else ctx.clearRect(0, 0, canvas.width, canvas.height);
  }
  requestAnimationFrame(frame);
}

// ==================== NAVIGATION ====================
function switchView(viewName) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  const target = document.getElementById(`view-${viewName}`);
  if (target) target.classList.add("active");

  document.querySelectorAll(".nav-item, .mob-nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.view === viewName);
  });

  if (viewName === "arena" && !state.currentExercise) {
    const firstId = state.stats?.next_exercise?.id || state.exercises[0]?.id;
    if (firstId) openExercise(firstId);
  }
  if (viewName === "settings") {
    loadSettingsView();
  }
}

// ==================== RENDERING: SIDEBAR & DASHBOARD ====================
function renderStats() {
  const s = state.stats;
  if (!s) return;

  // Sidebar profile
  document.getElementById("sbRankIcon").textContent = s.rank.icon;
  document.getElementById("sbRankTitle").textContent = s.rank.title;
  document.getElementById("sbRankLevel").textContent = `Nivel ${s.rank.level} · ${s.xp} XP`;
  document.getElementById("sbStreak").textContent = s.streak;
  document.getElementById("sbXpFill").style.width = `${s.rank.progress_pct}%`;
  document.getElementById("sbTodayXp").textContent = `Hoy: ${s.today_xp} / ${s.daily_goal_xp} XP`;
  document.getElementById("sbXpPct").textContent = `${s.rank.progress_pct}%`;
  document.getElementById("navRoadmapBadge").textContent = `${s.completed_core}/${s.total_core}`;

  // Mobile topbar sync
  const mobXp = document.getElementById("mobXpPill");
  if (mobXp) mobXp.textContent = `Nv.${s.rank.level} · ${s.xp} XP`;
  const mobSt = document.getElementById("mobStreak");
  if (mobSt) mobSt.textContent = s.streak;
  const mobDot = document.getElementById("mobGeminiDot");
  if (mobDot) mobDot.classList.toggle("connected", s.gemini_configured);

  // Gemini sidebar status
  const dot = document.getElementById("sbGeminiDot");
  dot.classList.toggle("connected", s.gemini_configured);
  document.getElementById("sbGeminiLabel").textContent = s.gemini_configured
    ? "Gemini Conectado"
    : "Gemini sin conectar";
  document.getElementById("sbGeminiModel").textContent = s.gemini_configured
    ? s.gemini_model
    : "Haz clic para configurar";

  // KPIs
  const solvedPct = s.total_core ? Math.round((s.completed_core / s.total_core) * 100) : 0;
  document.getElementById("kpiSolved").textContent = `${s.completed_core} / ${s.total_core}`;
  document.getElementById("kpiSolvedSub").textContent = `${solvedPct}% completado (+${s.custom_solved} en Dojo)`;
  document.getElementById("kpiDailyXp").textContent = `${s.today_xp} / ${s.daily_goal_xp}`;
  const dailyPct = Math.min(100, Math.round((s.today_xp / Math.max(1, s.daily_goal_xp)) * 100));
  document.getElementById("kpiDailyBar").style.width = `${dailyPct}%`;
  document.getElementById("kpiStreak").textContent = s.streak;
  document.getElementById("kpiLongestStreak").textContent = `Récord: ${s.longest_streak} días`;
  document.getElementById("kpiTotalXp").textContent = `${s.xp} XP`;
  document.getElementById("kpiNextRank").textContent =
    s.rank.xp_to_next > 0
      ? `Faltan ${s.rank.xp_to_next} XP para ${s.rank.next_title}`
      : "👑 ¡Rango máximo alcanzado!";

  // Next Mission Card
  const nextBox = document.getElementById("nextMissionBody");
  const nextTag = document.getElementById("nextExDiff");
  if (s.next_exercise) {
    const nx = s.next_exercise;
    nextTag.textContent = nx.difficulty;
    nextBox.innerHTML = `
      <div class="mission-title">${window.escapeHtml(nx.title)}</div>
      <p class="muted">${window.escapeHtml(nx.summary)}</p>
      <div class="mission-meta">
        <span class="tag tag-xp">+${nx.xp} XP</span>
        <span class="muted small">⏱️ ~10 min · Pruebas automáticas</span>
      </div>
      <button class="btn btn-primary" id="btnStartNextMission">💻 Empezar Este Reto Ahora</button>
    `;
    document.getElementById("btnStartNextMission").onclick = () => openExercise(nx.id);
  } else {
    nextTag.textContent = "Master";
    nextBox.innerHTML = `
      <div class="mission-title">🎉 ¡Completaste toda la Ruta Master!</div>
      <p class="muted">Sigue subiendo de nivel creando retos ilimitados en el AI Dojo o construyendo proyectos reales en el Laboratorio Python + Gemini.</p>
      <button class="btn btn-ai" onclick="switchView('dojo')">🥋 Ir al AI Dojo</button>
    `;
  }

  // Module Mastery bars
  const masteryEl = document.getElementById("moduleMasteryList");
  masteryEl.innerHTML = s.module_stats
    .map(
      (m) => `
      <div class="mastery-row">
        <div class="mastery-row-head">
          <span>${m.icon} <strong>${window.escapeHtml(m.title)}</strong></span>
          <span class="muted">${m.solved}/${m.total} (${m.pct}%)</span>
        </div>
        <div class="mastery-bar-track">
          <div class="mastery-bar-fill" style="width:${m.pct}%; background:${m.color}"></div>
        </div>
      </div>`
    )
    .join("");

  // Heatmap
  const hmEl = document.getElementById("activityHeatmap");
  hmEl.innerHTML = s.heatmap
    .map((day) => {
      let lvl = 0;
      if (day.xp >= 150) lvl = 3;
      else if (day.xp >= 60) lvl = 2;
      else if (day.xp > 0 || day.runs > 0) lvl = 1;
      const tip = `${day.date}: ${day.xp} XP · ${day.solved} retos · ${day.runs} ejecuciones`;
      return `<div class="hm-cell hm-${lvl}" title="${tip}"></div>`;
    })
    .join("");

  // Badges
  const unlockedCount = s.badges.filter((b) => b.unlocked).length;
  document.getElementById("badgeCountLabel").textContent = `${unlockedCount} / ${s.badges.length} desbloqueadas`;
  document.getElementById("badgesGrid").innerHTML = s.badges
    .map(
      (b) => `
      <div class="badge-card ${b.unlocked ? "unlocked" : ""}">
        <div class="badge-icon">${b.icon}</div>
        <div>
          <div class="badge-name">${window.escapeHtml(b.name)}</div>
          <div class="badge-desc">${window.escapeHtml(b.desc)}</div>
        </div>
      </div>`
    )
    .join("");
}

// ==================== ROADMAP ====================
function renderRoadmap() {
  const container = document.getElementById("roadmapContainer");
  const filter = state.roadmapFilter;

  container.innerHTML = state.modules
    .map((mod) => {
      const exs = state.exercises.filter((e) => {
        if (e.module_id !== mod.id) return false;
        if (filter === "completed") return e.status === "completed";
        if (filter === "pending") return e.status !== "completed";
        return true;
      });
      if (!exs.length) return "";
      const modTotal = state.exercises.filter((e) => e.module_id === mod.id).length;
      const modDone = state.exercises.filter(
        (e) => e.module_id === mod.id && e.status === "completed"
      ).length;

      return `
        <div class="module-block">
          <div class="module-header">
            <div class="module-title-wrap">
              <div class="module-icon-badge" style="background:${mod.color}26; border:1px solid ${mod.color}66">${mod.icon}</div>
              <div>
                <h2>Módulo ${mod.order}: ${window.escapeHtml(mod.title)}</h2>
                <div class="muted small">${window.escapeHtml(mod.subtitle)}</div>
              </div>
            </div>
            <span class="tag ${modDone === modTotal ? "tag-done" : ""}">${modDone} / ${modTotal} superados</span>
          </div>
          <div class="exercise-cards-grid">
            ${exs
              .map(
                (ex) => `
                <div class="ex-card ${ex.status === "completed" ? "completed" : ""}" data-open-ex="${ex.id}">
                  <div class="ex-card-top">
                    <span class="tag">${window.escapeHtml(ex.difficulty)}</span>
                    <span class="tag ${ex.status === "completed" ? "tag-done" : "tag-xp"}">
                      ${ex.status === "completed" ? "✓ Completado" : `+${ex.xp} XP`}
                    </span>
                  </div>
                  <div class="ex-card-title">${ex.order}. ${window.escapeHtml(ex.title)}</div>
                  <div class="ex-card-summary">${window.escapeHtml(ex.summary)}</div>
                  <div class="ex-card-footer">
                    <span>⏱️ ~${ex.estimated_minutes} min</span>
                    <span>${ex.best_review_score ? `✨ Review ${ex.best_review_score}/10` : "Abrir reto →"}</span>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </div>
      `;
    })
    .join("");

  container.querySelectorAll("[data-open-ex]").forEach((card) => {
    card.addEventListener("click", () => openExercise(card.dataset.openEx));
  });
}

// ==================== CODING ARENA ====================
function populateQuickSwitch() {
  const sel = document.getElementById("arenaQuickSwitch");
  const all = [...state.exercises, ...state.customChallenges];
  sel.innerHTML = all
    .map((e) => {
      const mark = e.status === "completed" ? "✓ " : "";
      const prefix = e.is_custom ? "[Dojo] " : `${e.order}. `;
      return `<option value="${e.id}">${mark}${prefix}${window.escapeHtml(e.title)}</option>`;
    })
    .join("");
  if (state.currentExercise) {
    sel.value = state.currentExercise.id;
  }
}

async function openExercise(exerciseId) {
  try {
    const detail = await api(`/api/exercise/${encodeURIComponent(exerciseId)}`);
    state.currentExercise = detail;
    state.lastErrorText = "";

    document.getElementById("arenaTitle").textContent = detail.title;
    document.getElementById("arenaDiffTag").textContent = detail.difficulty;
    document.getElementById("arenaXpTag").textContent = `+${detail.xp} XP`;
    document.getElementById("arenaDoneTag").classList.toggle("hidden", detail.status !== "completed");
    document.getElementById("arenaSummary").textContent = detail.summary;
    document.getElementById("arenaWhyAi").textContent = detail.why_ai;
    document.getElementById("arenaLessonMd").innerHTML = renderMarkdown(detail.lesson_md);
    document.getElementById("arenaChallengeMd").innerHTML = renderMarkdown(detail.challenge_md);

    // Hints reset
    const hintOut = document.getElementById("hintOutput");
    hintOut.classList.add("hidden");
    hintOut.innerHTML = "";

    // Tests list preview
    document.getElementById("tabTestCount").textContent = detail.tests.length;
    renderTestCases(
      detail.tests.map((t) => ({ ...t, passed: null, error: "" }))
    );

    // Mentor chat history
    renderChatHistory(detail.chat_history || []);
    document.getElementById("reviewResultBox").classList.add("hidden");

    // Editor
    state.arenaEditor.setValue(detail.saved_code || detail.starter_code);
    document.getElementById("editorSaveStatus").textContent = "Autoguardado listo";

    // Reset console
    document.getElementById("consoleTiming").textContent = "";
    document.getElementById("btnQuickExplainError").classList.add("hidden");
    document.getElementById("arenaConsole").innerHTML =
      `<div class="console-placeholder">Pulsa <strong>▶ Ejecutar</strong> para probar con <code>print()</code> o <strong>✓ Verificar Reto</strong> para validar todas las pruebas.</div>`;

    populateQuickSwitch();
    switchLeftTab("guide");
    switchView("arena");
  } catch (err) {
    showToast(err.message, "err");
  }
}

function switchLeftTab(tabName) {
  document.querySelectorAll(".panel-tab").forEach((t) => {
    t.classList.toggle("active", t.dataset.ltab === tabName);
  });
  document.querySelectorAll(".panel-body").forEach((p) => {
    p.classList.toggle("active", p.id === `ltab-${tabName}`);
  });
}

function renderTestCases(tests) {
  const el = document.getElementById("arenaTestsList");
  if (!tests.length) {
    el.innerHTML = `<p class="muted">Este reto no tiene pruebas configuradas.</p>`;
    return;
  }
  el.innerHTML = tests
    .map((t) => {
      const cls = t.passed === true ? "pass" : t.passed === false ? "fail" : "";
      const badge =
        t.passed === true
          ? `<span class="tag tag-done">✓ PASS</span>`
          : t.passed === false
          ? `<span class="tag" style="background:rgba(239,68,68,.2);color:#fca5a5">✗ FAIL</span>`
          : `<span class="tag">Pendiente</span>`;
      return `
        <div class="test-item ${cls}">
          <div class="test-item-head">
            <span>${window.escapeHtml(t.name)}</span>
            ${badge}
          </div>
          <div class="test-item-desc">${window.escapeHtml(t.description || "")}</div>
          ${t.error ? `<div class="test-item-error">${window.escapeHtml(t.error)}</div>` : ""}
        </div>`;
    })
    .join("");
}

async function runArenaCode() {
  if (!state.currentExercise) return;
  const code = state.arenaEditor.getValue();
  const btn = document.getElementById("btnRunCode");
  btn.disabled = true;
  setMobileArenaPane("console");
  document.getElementById("arenaConsole").innerHTML = `<div class="muted">Ejecutando en Python...</div>`;

  try {
    const res = await api("/api/exercise/run", "POST", {
      exercise_id: state.currentExercise.id,
      code,
    });
    document.getElementById("consoleTiming").textContent = `${res.duration_ms} ms`;

    let html = "";
    if (res.stdout) {
      html += `<pre class="out-stdout">${window.escapeHtml(res.stdout)}</pre>`;
    }
    if (res.stderr) {
      state.lastErrorText = res.stderr;
      html += `<pre class="out-stderr">${window.escapeHtml(res.stderr)}</pre>`;
      document.getElementById("btnQuickExplainError").classList.remove("hidden");
    } else {
      state.lastErrorText = "";
      document.getElementById("btnQuickExplainError").classList.add("hidden");
      if (!res.stdout) {
        html += `<div class="muted">✓ Código ejecutado sin errores (sin salida en pantalla).</div>`;
      }
    }
    if (res.error_tip) {
      html += `<div class="out-tip">${window.escapeHtml(res.error_tip)}</div>`;
    }
    document.getElementById("arenaConsole").innerHTML = html;
  } catch (err) {
    showToast(err.message, "err");
  } finally {
    btn.disabled = false;
  }
}

async function testArenaCode() {
  if (!state.currentExercise) return;
  const code = state.arenaEditor.getValue();
  const btn = document.getElementById("btnTestCode");
  btn.disabled = true;
  setMobileArenaPane("console");
  document.getElementById("arenaConsole").innerHTML = `<div class="muted">Ejecutando pruebas automáticas...</div>`;

  try {
    const data = await api("/api/exercise/test", "POST", {
      exercise_id: state.currentExercise.id,
      code,
    });
    const rep = data.report;
    state.stats = data.stats;
    renderStats();

    document.getElementById("consoleTiming").textContent = `${rep.duration_ms} ms`;
    renderTestCases(rep.tests);

    let html = "";
    if (rep.all_passed) {
      state.lastErrorText = "";
      document.getElementById("btnQuickExplainError").classList.add("hidden");
      html += `<div class="out-banner ok"><span>✅ ¡Todas las pruebas pasaron! (${rep.passed_count}/${rep.total_count})</span><span>Excelente trabajo</span></div>`;
      if (rep.stdout) {
        html += `<pre class="out-stdout">${window.escapeHtml(rep.stdout)}</pre>`;
      }

      // Update local state status
      state.currentExercise.status = "completed";
      document.getElementById("arenaDoneTag").classList.remove("hidden");
      const listMatch = [...state.exercises, ...state.customChallenges].find(
        (e) => e.id === state.currentExercise.id
      );
      if (listMatch) listMatch.status = "completed";
      renderRoadmap();
      renderDojoList();
      populateQuickSwitch();

      // Celebration modal
      openCelebrationModal(data.reward);
    } else {
      const firstErr =
        rep.compile_error ||
        (rep.tests.find((t) => !t.passed)?.error || "Algunas pruebas fallaron.");
      state.lastErrorText = firstErr;
      document.getElementById("btnQuickExplainError").classList.remove("hidden");

      html += `<div class="out-banner fail"><span>❌ ${rep.passed_count} / ${rep.total_count} pruebas aprobadas</span><span>Revisa la pestaña Pruebas</span></div>`;
      if (rep.compile_error) {
        html += `<pre class="out-stderr">${window.escapeHtml(rep.compile_error)}</pre>`;
      } else {
        const failed = rep.tests.filter((t) => !t.passed);
        for (const f of failed) {
          html += `<pre class="out-stderr">✗ ${window.escapeHtml(f.name)}\n${window.escapeHtml(f.error)}</pre>`;
        }
      }
      if (rep.error_tip) {
        html += `<div class="out-tip">${window.escapeHtml(rep.error_tip)}</div>`;
      }
      switchLeftTab("tests");
    }

    document.getElementById("arenaConsole").innerHTML = html;
  } catch (err) {
    showToast(err.message, "err");
  } finally {
    btn.disabled = false;
  }
}

function openCelebrationModal(reward) {
  launchConfetti();
  const modal = document.getElementById("celebrationModal");
  document.getElementById("celTitle").textContent = `¡${state.currentExercise.title} Superado!`;
  document.getElementById("celSubtitle").textContent = reward?.already_completed
    ? "Ya habías completado este reto antes. ¡Gran repaso para reforzar memoria muscular!"
    : "Todas las pruebas automáticas pasaron a la perfección.";
  document.getElementById("celXpPill").textContent =
    reward && reward.xp_gained > 0 ? `+${reward.xp_gained} XP Ganados` : "✓ Reto Reforzado";

  const badgesEl = document.getElementById("celBadges");
  if (reward?.new_badges?.length) {
    badgesEl.innerHTML = reward.new_badges
      .map(
        (b) =>
          `<div class="cel-badge-row">🏆 <strong>¡Nueva Insignia!</strong> ${b.icon} ${window.escapeHtml(b.name)}</div>`
      )
      .join("");
  } else {
    badgesEl.innerHTML = "";
  }
  modal.classList.remove("hidden");
}

// ==================== GEMINI MENTOR, HINTS, REVIEW ====================
async function requestHint(level) {
  if (!state.currentExercise) return;
  const out = document.getElementById("hintOutput");
  out.classList.remove("hidden");
  out.innerHTML = `<span class="muted">✨ Consultando pista nivel ${level}...</span>`;

  try {
    const res = await api("/api/ai/hint", "POST", {
      exercise_id: state.currentExercise.id,
      code: state.arenaEditor.getValue(),
      last_error: state.lastErrorText,
      level,
    });
    const srcBadge =
      res.source === "gemini"
        ? `<span class="tag tag-ai" style="margin-bottom:6px">✨ Pista Socrática Gemini · Nivel ${res.level}</span>`
        : `<span class="tag" style="margin-bottom:6px">💡 Pista Local · Nivel ${res.level}</span>`;
    out.innerHTML = `${srcBadge}<div>${renderMarkdown(res.hint)}</div>`;
  } catch (err) {
    out.innerHTML = `<span style="color:#fca5a5">${window.escapeHtml(err.message)}</span>`;
  }
}

async function explainLastErrorWithGemini() {
  if (!state.currentExercise) return;
  if (!state.lastErrorText) {
    showToast("Primero ejecuta o verifica tu código para capturar un error.", "err");
    return;
  }
  switchLeftTab("mentor");
  appendChatBubble("user", "🔍 Por favor explica el último error que me salió.");
  const placeholder = appendChatBubble("assistant", "Analizando tu código y el traceback con Gemini...");

  try {
    const res = await api("/api/ai/explain-error", "POST", {
      exercise_id: state.currentExercise.id,
      code: state.arenaEditor.getValue(),
      error_text: state.lastErrorText,
    });
    placeholder.innerHTML = renderMarkdown(res.explanation);
  } catch (err) {
    placeholder.innerHTML = `<span style="color:#fca5a5">${window.escapeHtml(err.message)}</span>`;
  }
}

async function requestCodeReview() {
  if (!state.currentExercise) return;
  switchLeftTab("mentor");
  const box = document.getElementById("reviewResultBox");
  box.classList.remove("hidden");
  box.innerHTML = `<div class="muted">✨ Gemini Staff Engineer está auditando tu código...</div>`;

  try {
    const data = await api("/api/ai/review", "POST", {
      exercise_id: state.currentExercise.id,
      code: state.arenaEditor.getValue(),
    });
    const r = data.review;
    state.stats = data.stats;
    renderStats();

    if (data.bonus?.bonus_xp > 0) {
      showToast(`✨ ¡+${data.bonus.bonus_xp} XP extra por Código Nivel Master!`, "ok");
      launchConfetti();
    }

    box.innerHTML = `
      <div class="review-score-row">
        <strong>✨ Code Review Nivel Master</strong>
        <span class="score-badge">${r.score} / 10</span>
      </div>
      <p><strong>${window.escapeHtml(r.verdict || "")}</strong></p>
      ${
        r.strengths?.length
          ? `<div style="margin-top:6px"><strong style="color:#6ee7b7">✓ Puntos fuertes:</strong><ul>${r.strengths
              .map((s) => `<li>${window.escapeHtml(s)}</li>`)
              .join("")}</ul></div>`
          : ""
      }
      ${
        r.improvements?.length
          ? `<div style="margin-top:6px"><strong style="color:#fcd34d">⚡ Mejoras Pythonic:</strong><ul>${r.improvements
              .map((s) => `<li>${window.escapeHtml(s)}</li>`)
              .join("")}</ul></div>`
          : ""
      }
      ${
        r.ai_engineering_tip
          ? `<div style="margin-top:6px"><strong style="color:#67e8f9">🤖 Tip de IA:</strong> ${window.escapeHtml(
              r.ai_engineering_tip
            )}</div>`
          : ""
      }
      ${
        r.master_refactor
          ? `<details style="margin-top:8px"><summary style="cursor:pointer;color:#c7d2fe;font-weight:700">Ver refactorización estilo Master</summary><pre style="margin-top:6px;background:#080c16;padding:8px;border-radius:8px;overflow:auto"><code>${window.highlightPython(
              r.master_refactor
            )}</code></pre></details>`
          : ""
      }
    `;
  } catch (err) {
    box.innerHTML = `<span style="color:#fca5a5">${window.escapeHtml(err.message)}</span>`;
  }
}

function renderChatHistory(history) {
  const stream = document.getElementById("mentorChatStream");
  stream.innerHTML = `
    <div class="chat-msg assistant">
      <div class="chat-avatar">🤖</div>
      <div class="chat-bubble markdown-body">
        ¡Hola! Soy tu <strong>Mentor Gemini</strong>. Veo el reto actual y el código de tu editor. Pregúntame lo que necesites sobre Python o cómo conectar esto con IA.
      </div>
    </div>
  `;
  for (const msg of history) {
    appendChatBubble(msg.role === "user" ? "user" : "assistant", msg.content, true);
  }
}

function appendChatBubble(role, content, isMarkdown = true) {
  const stream = document.getElementById("mentorChatStream");
  const row = document.createElement("div");
  row.className = `chat-msg ${role}`;
  row.innerHTML = `
    <div class="chat-avatar">${role === "user" ? "🧑" : "🤖"}</div>
    <div class="chat-bubble markdown-body">${isMarkdown ? renderMarkdown(content) : window.escapeHtml(content)}</div>
  `;
  stream.appendChild(row);
  stream.scrollTop = stream.scrollHeight;
  return row.querySelector(".chat-bubble");
}

async function sendMentorChat(e) {
  e.preventDefault();
  if (!state.currentExercise) return;
  const input = document.getElementById("mentorChatInput");
  const msg = input.value.trim();
  if (!msg) return;

  input.value = "";
  appendChatBubble("user", msg, false);
  const bubble = appendChatBubble("assistant", "Pensando con Gemini...", false);

  try {
    const res = await api("/api/ai/chat", "POST", {
      exercise_id: state.currentExercise.id,
      code: state.arenaEditor.getValue(),
      message: msg,
    });
    bubble.innerHTML = renderMarkdown(res.reply);
  } catch (err) {
    bubble.innerHTML = `<span style="color:#fca5a5">${window.escapeHtml(err.message)}</span>`;
  }
}

// ==================== AI DOJO ====================
function renderDojoList() {
  const el = document.getElementById("dojoList");
  document.getElementById("dojoCountLabel").textContent = `${state.customChallenges.length} retos`;

  if (!state.customChallenges.length) {
    el.innerHTML = `
      <div class="card" style="grid-column:1/-1;text-align:center;padding:30px">
        <p class="muted">Todavía no has generado retos en el AI Dojo. Elige un tema arriba y deja que Gemini fabrique tu primer entrenamiento a medida.</p>
      </div>`;
    return;
  }

  el.innerHTML = state.customChallenges
    .map(
      (c) => `
      <div class="ex-card ${c.status === "completed" ? "completed" : ""}" data-open-dojo="${c.id}">
        <div class="ex-card-top">
          <span class="tag tag-ai">${window.escapeHtml(c.difficulty)}</span>
          <span class="tag ${c.status === "completed" ? "tag-done" : "tag-xp"}">
            ${c.status === "completed" ? "✓ Superado" : `+${c.xp} XP`}
          </span>
        </div>
        <div class="ex-card-title">${window.escapeHtml(c.title)}</div>
        <div class="ex-card-summary">${window.escapeHtml(c.summary)}</div>
        <div class="ex-card-footer">
          <span>🥋 ${window.escapeHtml(c.style || "AI Dojo")}</span>
          <span>Resolver →</span>
        </div>
      </div>`
    )
    .join("");

  el.querySelectorAll("[data-open-dojo]").forEach((card) => {
    card.addEventListener("click", () => openExercise(card.dataset.openDojo));
  });
}

async function generateDojoChallenge() {
  const topic = document.getElementById("dojoTopic").value.trim() || "Decoradores avanzados en Python";
  const difficulty = document.getElementById("dojoDifficulty").value;
  const style = document.getElementById("dojoStyle").value;
  const btn = document.getElementById("btnGenerateDojo");
  const statusEl = document.getElementById("dojoStatusMsg");

  btn.disabled = true;
  statusEl.textContent = "✨ Gemini está diseñando el reto y autoverificando sus pruebas en Python...";

  try {
    const res = await api("/api/ai/generate-challenge", "POST", { topic, difficulty, style });
    state.customChallenges.unshift(res.challenge);
    renderDojoList();
    populateQuickSwitch();
    showToast("🥋 ¡Reto generado y verificado! Abriendo en la Arena...", "ok");
    statusEl.textContent = "";
    openExercise(res.challenge.id);
  } catch (err) {
    statusEl.textContent = "";
    showToast(err.message, "err");
  } finally {
    btn.disabled = false;
  }
}

// ==================== AI LAB ====================
function renderLabTemplates() {
  const bar = document.getElementById("labTemplatesBar");
  bar.innerHTML = state.labTemplates
    .map(
      (tpl) => `
      <button class="lab-tpl-btn ${tpl.id === state.activeLabTplId ? "active" : ""}" data-lab-tpl="${tpl.id}">
        <span>${window.escapeHtml(tpl.title)}</span>
        <span class="tag tag-ai">${window.escapeHtml(tpl.badge)}</span>
      </button>`
    )
    .join("");

  bar.querySelectorAll("[data-lab-tpl]").forEach((btn) => {
    btn.addEventListener("click", () => selectLabTemplate(btn.dataset.labTpl));
  });
}

function selectLabTemplate(tplId) {
  const tpl = state.labTemplates.find((t) => t.id === tplId);
  if (!tpl) return;
  state.activeLabTplId = tpl.id;
  state.labEditor.setValue(tpl.code);
  renderLabTemplates();
  setMobileLabPane("output");
  document.getElementById("labConsole").innerHTML =
    `<div class="console-placeholder"><strong>${window.escapeHtml(tpl.title)}</strong>: ${window.escapeHtml(tpl.description)}<br><br>Pulsa <strong>▶ Ejecutar Script Python + IA</strong> para probarlo en vivo.</div>`;
}

async function runLabCode() {
  const btn = document.getElementById("btnRunLab");
  btn.disabled = true;
  document.getElementById("labConsole").innerHTML =
    `<div class="muted">📡 Ejecutando script Python y conectando con Gemini...</div>`;

  try {
    const res = await api("/api/lab/run", "POST", { code: state.labEditor.getValue() });
    document.getElementById("labTiming").textContent = `${res.duration_ms} ms`;
    let html = "";
    if (res.stdout) html += `<pre class="out-stdout">${window.escapeHtml(res.stdout)}</pre>`;
    if (res.stderr) html += `<pre class="out-stderr">${window.escapeHtml(res.stderr)}</pre>`;
    if (res.error_tip) html += `<div class="out-tip">${window.escapeHtml(res.error_tip)}</div>`;
    if (!html) html = `<div class="muted">✓ Script terminado sin salida.</div>`;
    document.getElementById("labConsole").innerHTML = html;
  } catch (err) {
    showToast(err.message, "err");
  } finally {
    btn.disabled = false;
  }
}

// ==================== SETTINGS & COACH ====================
async function loadSettingsView() {
  try {
    const s = await api("/api/settings");
    document.getElementById("setModel").value = s.model || "gemini-2.5-flash";
    document.getElementById("setDailyGoal").value = s.daily_goal_xp || 100;
    document.getElementById("setApiKey").value = "";
    document.getElementById("btnLogoutPin")?.classList.toggle("hidden", !s.pin_protected);
    document.getElementById("setKeyStatus").textContent = s.has_api_key
      ? `Clave guardada localmente: ${s.masked_api_key} (deja vacío para conservarla)`
      : "Sin clave guardada todavía.";
  } catch (err) {
    showToast(err.message, "err");
  }
}

async function saveSettings() {
  const apiKey = document.getElementById("setApiKey").value.trim();
  const model = document.getElementById("setModel").value.trim();
  const dailyGoal = parseInt(document.getElementById("setDailyGoal").value, 10) || 100;

  try {
    const res = await api("/api/settings", "POST", {
      api_key: apiKey,
      model,
      daily_goal_xp: dailyGoal,
    });
    state.stats = res.stats;
    renderStats();
    document.getElementById("setApiKey").value = "";
    document.getElementById("setKeyStatus").textContent = res.has_api_key
      ? `Clave guardada localmente: ${res.masked_api_key}`
      : "Sin clave guardada.";
    showToast("✅ Configuración guardada correctamente.", "ok");
  } catch (err) {
    showToast(err.message, "err");
  }
}

async function testGeminiConnection() {
  const apiKey = document.getElementById("setApiKey").value.trim();
  const model = document.getElementById("setModel").value.trim();
  const box = document.getElementById("geminiTestResult");
  const btn = document.getElementById("btnTestGemini");
  btn.disabled = true;
  box.className = "test-result-box";
  box.classList.remove("hidden");
  box.textContent = "⚡ Probando conexión real con Google Gemini API...";

  try {
    const res = await api("/api/settings/test", "POST", { api_key: apiKey, model });
    document.getElementById("setModel").value = res.model;
    if (res.available_models?.length) {
      document.getElementById("modelSuggestions").innerHTML = res.available_models
        .map((m) => `<option value="${window.escapeHtml(m)}"></option>`)
        .join("");
    }
    box.className = "test-result-box ok";
    box.innerHTML = `
      <strong>✅ ¡Conexión exitosa con ${window.escapeHtml(res.model)}!</strong> (${res.latency_ms} ms)<br>
      <div style="margin-top:6px">🤖 "${window.escapeHtml(res.message)}"</div>
      ${
        res.available_models?.length
          ? `<div class="small" style="margin-top:6px;opacity:.85">Modelos detectados en tu cuenta: ${res.available_models.slice(0, 6).join(", ")}</div>`
          : ""
      }
    `;
    await bootstrap(false);
    showToast("🤖 ¡Gemini conectado y listo!", "ok");
  } catch (err) {
    box.className = "test-result-box err";
    box.textContent = `❌ ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

async function askDailyCoach() {
  const btn = document.getElementById("btnAskCoach");
  const box = document.getElementById("coachContent");
  btn.disabled = true;
  box.innerHTML = `<p class="muted">✨ Gemini está analizando tu racha, XP y módulos para diseñar tu micro-sesión de hoy...</p>`;
  try {
    const res = await api("/api/ai/coach", "POST", {});
    box.innerHTML = renderMarkdown(res.advice);
  } catch (err) {
    box.innerHTML = `<p style="color:#fca5a5">${window.escapeHtml(err.message)}</p>`;
  } finally {
    btn.disabled = false;
  }
}

// ==================== BOOTSTRAP & EVENTS ====================
async function bootstrap(initEditors = true) {
  const data = await api("/api/bootstrap");
  state.modules = data.modules;
  state.exercises = data.exercises;
  state.customChallenges = data.custom_challenges;
  state.labTemplates = data.ai_lab_templates;
  state.stats = data.stats;

  renderStats();
  renderRoadmap();
  renderDojoList();
  populateQuickSwitch();

  if (initEditors) {
    state.arenaEditor = new window.PyCodeEditor(document.getElementById("arenaEditorMount"), {
      onChange: (code) => {
        if (!state.currentExercise) return;
        document.getElementById("editorSaveStatus").textContent = "Guardando...";
        clearTimeout(state.saveTimer);
        state.saveTimer = setTimeout(async () => {
          try {
            await api("/api/exercise/save", "POST", {
              exercise_id: state.currentExercise.id,
              code,
            });
            document.getElementById("editorSaveStatus").textContent = "✓ Guardado";
          } catch {}
        }, 700);
      },
      onRun: runArenaCode,
      onTest: testArenaCode,
    });

    state.labEditor = new window.PyCodeEditor(document.getElementById("labEditorMount"), {
      onRun: runLabCode,
      onTest: runLabCode,
    });

    if (state.labTemplates.length) {
      selectLabTemplate(state.labTemplates[0].id);
    }
  }
}

function bindEvents() {
  // Navigation
  document.querySelectorAll("[data-view]").forEach((btn) => {
    btn.addEventListener("click", () => switchView(btn.dataset.view));
  });

  // Dashboard
  document.getElementById("dashContinueBtn").addEventListener("click", () => {
    const id = state.stats?.next_exercise?.id || state.exercises[0]?.id;
    if (id) openExercise(id);
  });
  document.getElementById("btnAskCoach").addEventListener("click", askDailyCoach);

  // Roadmap filters
  document.querySelectorAll(".filter-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".filter-chip").forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      state.roadmapFilter = chip.dataset.filter;
      renderRoadmap();
    });
  });

  // Arena controls
  document.getElementById("arenaQuickSwitch").addEventListener("change", (e) => {
    if (e.target.value) openExercise(e.target.value);
  });
  document.getElementById("btnRunCode").addEventListener("click", runArenaCode);
  document.getElementById("btnTestCode").addEventListener("click", testArenaCode);
  document.getElementById("btnResetCode").addEventListener("click", () => {
    if (!state.currentExercise) return;
    if (confirm("¿Restaurar el código inicial de este ejercicio?")) {
      state.arenaEditor.setValue(state.currentExercise.starter_code);
    }
  });
  document.getElementById("btnRevealSolution").addEventListener("click", async () => {
    if (!state.currentExercise) return;
    if (!confirm("¿Seguro que quieres cargar la Solución Master en el editor? Te recomendamos intentar primero con Pista 1 y 2.")) return;
    try {
      const res = await api("/api/exercise/solution", "POST", {
        exercise_id: state.currentExercise.id,
      });
      state.arenaEditor.setValue(res.solution_code);
      showToast("Solución Master cargada. ¡Estúdiala y ejecuta las pruebas!", "ok");
    } catch (err) {
      showToast(err.message, "err");
    }
  });

  // Left panel tabs
  document.querySelectorAll(".panel-tab").forEach((tab) => {
    tab.addEventListener("click", () => switchLeftTab(tab.dataset.ltab));
  });

  // Progressive Hints
  document.querySelectorAll(".hint-btn").forEach((btn) => {
    btn.addEventListener("click", () => requestHint(parseInt(btn.dataset.level, 10)));
  });

  // Mentor actions
  document.getElementById("btnMentorReview").addEventListener("click", requestCodeReview);
  document.getElementById("btnMentorExplainErr").addEventListener("click", explainLastErrorWithGemini);
  document.getElementById("btnQuickExplainError").addEventListener("click", explainLastErrorWithGemini);
  document.getElementById("mentorChatForm").addEventListener("submit", sendMentorChat);
  document.getElementById("btnClearChat").addEventListener("click", async () => {
    if (!state.currentExercise) return;
    await api("/api/ai/chat/clear", "POST", { exercise_id: state.currentExercise.id });
    renderChatHistory([]);
    showToast("Chat reiniciado.", "ok");
  });

  // AI Dojo
  document.querySelectorAll(".chip-btn").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.getElementById("dojoTopic").value = chip.dataset.topic;
    });
  });
  document.getElementById("btnGenerateDojo").addEventListener("click", generateDojoChallenge);

  // AI Lab
  document.getElementById("btnRunLab").addEventListener("click", runLabCode);

  // Settings
  document.getElementById("btnSaveSettings").addEventListener("click", saveSettings);
  document.getElementById("btnTestGemini").addEventListener("click", testGeminiConnection);
  document.getElementById("btnResetProgress").addEventListener("click", async () => {
    if (!confirm("¿Seguro que quieres reiniciar todo tu XP, rachas e insignias a cero?")) return;
    try {
      await api("/api/progress/reset", "POST", {});
      await bootstrap(false);
      showToast("Progreso reiniciado.", "ok");
    } catch (err) {
      showToast(err.message, "err");
    }
  });

  // Celebration Modal
  const closeModal = () => document.getElementById("celebrationModal").classList.add("hidden");
  document.getElementById("btnCelClose").addEventListener("click", closeModal);
  document.getElementById("btnCelReview").addEventListener("click", () => {
    closeModal();
    requestCodeReview();
  });
  document.getElementById("btnCelNext").addEventListener("click", () => {
    closeModal();
    const nextId = state.stats?.next_exercise?.id;
    if (nextId) openExercise(nextId);
    else switchView("dojo");
  });
}

window.switchView = switchView;

function setMobileArenaPane(pane) {
  const split = document.getElementById("arenaSplit");
  if (!split) return;
  split.dataset.activeMpane = pane;
  document.querySelectorAll("#mobileArenaTabs .mp-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.mpane === pane);
  });
  if (pane === "guide") switchLeftTab("guide");
  if (pane === "mentor") switchLeftTab("mentor");
}

function setMobileLabPane(pane) {
  const split = document.getElementById("labSplit");
  if (!split) return;
  split.dataset.activeMlab = pane;
  document.querySelectorAll("#mobileLabTabs .mp-tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.mlab === pane);
  });
}

let deferredInstallPrompt = null;

function initMobileAndPwa() {
  // Service Worker for PWA installability
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;
    document.getElementById("btnInstallPwa")?.classList.remove("hidden");
  });

  document.getElementById("btnInstallPwa")?.addEventListener("click", async () => {
    if (!deferredInstallPrompt) return;
    deferredInstallPrompt.prompt();
    await deferredInstallPrompt.userChoice;
    deferredInstallPrompt = null;
    document.getElementById("btnInstallPwa")?.classList.add("hidden");
  });

  // Mobile segmented tabs
  document.querySelectorAll("#mobileArenaTabs .mp-tab").forEach((btn) => {
    btn.addEventListener("click", () => setMobileArenaPane(btn.dataset.mpane));
  });
  document.querySelectorAll("#mobileLabTabs .mp-tab").forEach((btn) => {
    btn.addEventListener("click", () => setMobileLabPane(btn.dataset.mlab));
  });

  // Python touch symbol keybars
  document.querySelectorAll(".py-keybar").forEach((bar) => {
    const target = bar.dataset.targetEditor;
    bar.querySelectorAll(".pk-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const ed = target === "lab" ? state.labEditor : state.arenaEditor;
        if (!ed) return;
        ed.insertSnippet(btn.dataset.ins || "", parseInt(btn.dataset.back || "0", 10));
      });
    });
  });

  // Export & Import JSON progress backup
  document.getElementById("btnExportBackup")?.addEventListener("click", async () => {
    try {
      const backup = await api("/api/progress/export");
      const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `pymaster_respaldo_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
      showToast("📥 Respaldo JSON descargado.", "ok");
    } catch (err) {
      showToast(err.message, "err");
    }
  });

  const fileInput = document.getElementById("importBackupFile");
  document.getElementById("btnImportBackup")?.addEventListener("click", () => fileInput?.click());
  fileInput?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text());
      await api("/api/progress/import", "POST", parsed);
      await bootstrap(false);
      showToast("✅ Progreso restaurado correctamente.", "ok");
    } catch (err) {
      showToast(`Error al restaurar: ${err.message}`, "err");
    } finally {
      fileInput.value = "";
    }
  });

  // PIN login / logout
  document.getElementById("pinLoginForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pin = document.getElementById("pinInput").value.trim();
    const errEl = document.getElementById("pinErrorMsg");
    errEl.textContent = "";
    try {
      await api("/api/auth/login", "POST", { pin });
      document.getElementById("pinLockModal").classList.add("hidden");
      document.getElementById("pinInput").value = "";
      await bootstrap(!state.arenaEditor);
      showToast("🔓 ¡Bienvenido de vuelta a PyMaster AI!", "ok");
    } catch (err) {
      errEl.textContent = err.message;
    }
  });

  document.getElementById("btnLogoutPin")?.addEventListener("click", async () => {
    await api("/api/auth/logout", "POST", {});
    document.getElementById("pinLockModal").classList.remove("hidden");
    showToast("🔒 Sesión bloqueada.", "ok");
  });
}

// Keep mobile arena pane aligned when opening Mentor actions
const _origSwitchLeftTab = switchLeftTab;
switchLeftTab = function (tabName) {
  _origSwitchLeftTab(tabName);
  if (window.innerWidth <= 960 && (tabName === "mentor" || tabName === "guide")) {
    const split = document.getElementById("arenaSplit");
    if (split) {
      split.dataset.activeMpane = tabName;
      document.querySelectorAll("#mobileArenaTabs .mp-tab").forEach((b) => {
        b.classList.toggle("active", b.dataset.mpane === tabName);
      });
    }
  }
};

document.addEventListener("DOMContentLoaded", async () => {
  bindEvents();
  initMobileAndPwa();
  try {
    const auth = await api("/api/auth/status");
    if (auth.pin_required && !auth.authenticated) {
      document.getElementById("pinLockModal").classList.remove("hidden");
      document.getElementById("pinInput")?.focus();
      return;
    }
    await bootstrap(true);
  } catch (err) {
    showToast(`Error cargando aplicación: ${err.message}`, "err");
  }
});
