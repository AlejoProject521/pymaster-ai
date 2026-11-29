/**
 * PyCodeEditor — Editor de código Python ligero con resaltado de sintaxis,
 * numeración de líneas, auto-indentación y atajos de teclado (sin CDNs).
 */

const PY_KEYWORDS = new Set([
  "False", "None", "True", "and", "as", "assert", "async", "await",
  "break", "class", "continue", "def", "del", "elif", "else", "except",
  "finally", "for", "from", "global", "if", "import", "in", "is",
  "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
  "while", "with", "yield", "match", "case"
]);

const PY_BUILTINS = new Set([
  "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float",
  "frozenset", "getattr", "hasattr", "int", "isinstance", "issubclass",
  "iter", "len", "list", "map", "max", "min", "next", "object", "open",
  "print", "property", "range", "repr", "reversed", "round", "set",
  "setattr", "slice", "sorted", "staticmethod", "classmethod", "str",
  "sum", "super", "tuple", "type", "zip", "Exception", "ValueError",
  "TypeError", "KeyError", "RuntimeError", "IndexError", "AttributeError",
  "ZeroDivisionError", "AssertionError"
]);

function escapeHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function highlightPython(code) {
  // Single-pass tokenizer: comments, triple-strings, strings, decorators, numbers, identifiers
  const tokenRe =
    /(#[^\n]*)|([fFrRbBuU]{0,2}(?:"""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'))|(@[A-Za-z_][A-Za-z0-9_.]*)|(\b\d+(?:\.\d+)?\b)|(\b[A-Za-z_][A-Za-z0-9_]*\b)/g;

  let out = "";
  let lastIndex = 0;
  let prevKeyword = "";

  let match;
  while ((match = tokenRe.exec(code)) !== null) {
    if (match.index > lastIndex) {
      const gap = code.slice(lastIndex, match.index);
      out += escapeHtml(gap);
      if (gap.trim()) prevKeyword = "";
    }

    const [full, comment, strLit, decorator, num, ident] = match;
    if (comment) {
      out += `<span class="tok-com">${escapeHtml(comment)}</span>`;
      prevKeyword = "";
    } else if (strLit) {
      out += `<span class="tok-str">${escapeHtml(strLit)}</span>`;
      prevKeyword = "";
    } else if (decorator) {
      out += `<span class="tok-dec">${escapeHtml(decorator)}</span>`;
      prevKeyword = "";
    } else if (num) {
      out += `<span class="tok-num">${escapeHtml(num)}</span>`;
      prevKeyword = "";
    } else if (ident) {
      if (PY_KEYWORDS.has(ident)) {
        out += `<span class="tok-kw">${ident}</span>`;
        prevKeyword = ident === "def" || ident === "class" ? ident : "";
      } else if (prevKeyword === "def" || prevKeyword === "class") {
        out += `<span class="tok-fn">${ident}</span>`;
        prevKeyword = "";
      } else if (PY_BUILTINS.has(ident)) {
        out += `<span class="tok-bi">${ident}</span>`;
        prevKeyword = "";
      } else {
        out += escapeHtml(ident);
        prevKeyword = "";
      }
    } else {
      out += escapeHtml(full);
    }

    lastIndex = tokenRe.lastIndex;
  }

  if (lastIndex < code.length) {
    out += escapeHtml(code.slice(lastIndex));
  }
  // Trailing newline keeps highlight scroll height aligned with textarea
  if (code.endsWith("\n")) {
    out += " ";
  }
  return out;
}

class PyCodeEditor {
  constructor(mountEl, options = {}) {
    this.mountEl = mountEl;
    this.onChange = options.onChange || (() => {});
    this.onRun = options.onRun || (() => {});
    this.onTest = options.onTest || (() => {});

    this.mountEl.innerHTML = `
      <div class="py-editor">
        <div class="py-gutter">1</div>
        <div class="py-stage">
          <pre class="py-highlight" aria-hidden="true"><code></code></pre>
          <textarea class="py-textarea" spellcheck="false" autocomplete="off" autocapitalize="off" autocorrect="off"></textarea>
        </div>
      </div>
    `;

    this.gutter = this.mountEl.querySelector(".py-gutter");
    this.highlightPre = this.mountEl.querySelector(".py-highlight");
    this.highlightCode = this.mountEl.querySelector(".py-highlight code");
    this.textarea = this.mountEl.querySelector(".py-textarea");

    this._bindEvents();
    this.render();
  }

  _bindEvents() {
    this.textarea.addEventListener("input", () => {
      this.render();
      this.onChange(this.getValue());
    });

    this.textarea.addEventListener("scroll", () => {
      this.highlightPre.scrollTop = this.textarea.scrollTop;
      this.highlightPre.scrollLeft = this.textarea.scrollLeft;
      this.gutter.scrollTop = this.textarea.scrollTop;
    });

    this.textarea.addEventListener("keydown", (e) => {
      // Ctrl+Shift+Enter -> Verify tests
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === "Enter") {
        e.preventDefault();
        this.onTest();
        return;
      }
      // Ctrl+Enter -> Run code
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        this.onRun();
        return;
      }

      const ta = this.textarea;
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      const val = ta.value;

      // Tab / Shift+Tab indentation
      if (e.key === "Tab") {
        e.preventDefault();
        if (start === end && !e.shiftKey) {
          ta.value = val.slice(0, start) + "    " + val.slice(end);
          ta.selectionStart = ta.selectionEnd = start + 4;
        } else {
          const lineStart = val.lastIndexOf("\n", start - 1) + 1;
          const block = val.slice(lineStart, end);
          const lines = block.split("\n");
          let deltaStart = 0;
          const transformed = lines.map((line, idx) => {
            if (e.shiftKey) {
              if (line.startsWith("    ")) {
                if (idx === 0) deltaStart = -Math.min(4, start - lineStart);
                return line.slice(4);
              }
              const spaces = line.match(/^ +/);
              if (spaces) {
                const cut = Math.min(4, spaces[0].length);
                if (idx === 0) deltaStart = -Math.min(cut, start - lineStart);
                return line.slice(cut);
              }
              return line;
            } else {
              if (idx === 0) deltaStart = 4;
              return "    " + line;
            }
          });
          const replacement = transformed.join("\n");
          ta.value = val.slice(0, lineStart) + replacement + val.slice(end);
          ta.selectionStart = Math.max(lineStart, start + deltaStart);
          ta.selectionEnd = lineStart + replacement.length;
        }
        this.render();
        this.onChange(this.getValue());
        return;
      }

      // Smart Enter auto-indent
      if (e.key === "Enter" && !e.ctrlKey && !e.metaKey) {
        e.preventDefault();
        const lineStart = val.lastIndexOf("\n", start - 1) + 1;
        const currentLine = val.slice(lineStart, start);
        const indentMatch = currentLine.match(/^ */);
        let indent = indentMatch ? indentMatch[0] : "";
        if (currentLine.trimEnd().endsWith(":")) {
          indent += "    ";
        }
        const insertion = "\n" + indent;
        ta.value = val.slice(0, start) + insertion + val.slice(end);
        ta.selectionStart = ta.selectionEnd = start + insertion.length;
        this.render();
        this.onChange(this.getValue());
      }
    });
  }

  getValue() {
    return this.textarea.value;
  }

  setValue(code) {
    this.textarea.value = code || "";
    this.textarea.scrollTop = 0;
    this.textarea.scrollLeft = 0;
    this.render();
  }

  insertSnippet(text, cursorBack = 0) {
    const ta = this.textarea;
    const start = ta.selectionStart ?? ta.value.length;
    const end = ta.selectionEnd ?? ta.value.length;
    const val = ta.value;
    ta.value = val.slice(0, start) + text + val.slice(end);
    const nextPos = Math.max(0, start + text.length - cursorBack);
    ta.focus();
    ta.selectionStart = ta.selectionEnd = nextPos;
    this.render();
    this.onChange(this.getValue());
  }

  render() {
    const val = this.textarea.value;
    this.highlightCode.innerHTML = highlightPython(val);
    const lineCount = Math.max(1, val.split("\n").length);
    let nums = "";
    for (let i = 1; i <= lineCount; i++) {
      nums += i + (i < lineCount ? "\n" : "");
    }
    this.gutter.textContent = nums;
    this.highlightPre.scrollTop = this.textarea.scrollTop;
    this.highlightPre.scrollLeft = this.textarea.scrollLeft;
    this.gutter.scrollTop = this.textarea.scrollTop;
  }
}

window.PyCodeEditor = PyCodeEditor;
window.highlightPython = highlightPython;
window.escapeHtml = escapeHtml;
