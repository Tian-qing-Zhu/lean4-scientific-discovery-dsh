/* ============================================================================
   SciDiscovery Client Frontend — Minimalist Claude-Green UI & Token Router
   ============================================================================ */

const state = {
  engine: null,
  router: null,
  samples: null,
  selectedProviderId: "gemini",
  pendingEdits: {
    active_preset: "hybrid_tri_crown",
    providers: {},
    role_routing: {},
    token_governor: {},
  },
  attachedFile: null, // { filename, content }
  history: [],
  artifacts: {},
  activeArtifactId: null,
  drawerSubView: "lecture", // "lecture" | "code"
  lectureLang: "bilingual", // "bilingual" | "zh" | "en"
  lectureExpandAll: false,
  clientVersion: null,
  loadedBuildId: null,
  latestDiskVersion: null,
  versionPollTimer: null,
  busy: false,
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

const _UNICODE_TO_TEX_MAP = [
  [/ℝ/g, "\\mathbb{R}"],
  [/ℕ/g, "\\mathbb{N}"],
  [/ℤ/g, "\\mathbb{Z}"],
  [/ℂ/g, "\\mathbb{C}"],
  [/ℚ/g, "\\mathbb{Q}"],
  [/≤/g, "\\le "],
  [/≥/g, "\\ge "],
  [/≠/g, "\\neq "],
  [/≈/g, "\\approx "],
  [/≡/g, "\\equiv "],
  [/∝/g, "\\propto "],
  [/≪/g, "\\ll "],
  [/≫/g, "\\gg "],
  [/⟹/g, "\\Longrightarrow "],
  [/⟺/g, "\\Longleftrightarrow "],
  [/↦/g, "\\mapsto "],
  [/→/g, "\\to "],
  [/←/g, "\\leftarrow "],
  [/↓/g, "\\downarrow "],
  [/↑/g, "\\uparrow "],
  [/±/g, "\\pm "],
  [/∓/g, "\\mp "],
  [/×/g, "\\times "],
  [/·/g, "\\cdot "],
  [/∞/g, "\\infty "],
  [/∂/g, "\\partial "],
  [/∇/g, "\\nabla "],
  [/ℏ/g, "\\hbar "],
  [/∈/g, "\\in "],
  [/∉/g, "\\notin "],
  [/⊂/g, "\\subset "],
  [/⊆/g, "\\subseteq "],
  [/∪/g, "\\cup "],
  [/∩/g, "\\cap "],
  [/∀/g, "\\forall "],
  [/∃/g, "\\exists "],
  [/∧/g, "\\land "],
  [/∨/g, "\\lor "],
  [/¬/g, "\\neg "],
  [/α/g, "\\alpha "],
  [/β/g, "\\beta "],
  [/γ/g, "\\gamma "],
  [/Γ/g, "\\Gamma "],
  [/δ/g, "\\delta "],
  [/Δ/g, "\\Delta "],
  [/ε/g, "\\varepsilon "],
  [/ζ/g, "\\zeta "],
  [/η/g, "\\eta "],
  [/θ/g, "\\theta "],
  [/Θ/g, "\\Theta "],
  [/κ/g, "\\kappa "],
  [/λ/g, "\\lambda "],
  [/Λ/g, "\\Lambda "],
  [/μ/g, "\\mu "],
  [/ν/g, "\\nu "],
  [/ξ/g, "\\xi "],
  [/π/g, "\\pi "],
  [/Π/g, "\\Pi "],
  [/ρ/g, "\\rho "],
  [/σ/g, "\\sigma "],
  [/Σ/g, "\\Sigma "],
  [/τ/g, "\\tau "],
  [/φ/g, "\\varphi "],
  [/Φ/g, "\\Phi "],
  [/χ/g, "\\chi "],
  [/ψ/g, "\\psi "],
  [/Ψ/g, "\\Psi "],
  [/ω/g, "\\omega "],
  [/Ω/g, "\\Omega "],
  [/⁰/g, "^{0}"],
  [/¹/g, "^{1}"],
  [/²/g, "^{2}"],
  [/³/g, "^{3}"],
  [/⁴/g, "^{4}"],
  [/⁵/g, "^{5}"],
  [/⁶/g, "^{6}"],
  [/⁷/g, "^{7}"],
  [/⁸/g, "^{8}"],
  [/⁹/g, "^{9}"],
  [/⁺/g, "^{+}"],
  [/⁻/g, "^{-}"],
];

function normalizeTexForKatex(rawTex) {
  let t = String(rawTex ?? "").trim();
  t = t
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&amp;/g, "&")
    .replace(/\\begin\{equation\*?\}/g, "")
    .replace(/\\end\{equation\*?\}/g, "")
    .replace(/\\begin\{align\*?\}/g, "\\begin{aligned}")
    .replace(/\\end\{align\*?\}/g, "\\end{aligned}")
    .replace(/\\begin\{gather\*?\}/g, "\\begin{gathered}")
    .replace(/\\end\{gather\*?\}/g, "\\end{gathered}")
    .replace(/\\begin\{multline\*?\}/g, "\\begin{gathered}")
    .replace(/\\end\{multline\*?\}/g, "\\end{gathered}")
    .replace(/\\tag\{([^}]*)\}/g, " \\quad \\text{($1)}")
    // Strip optional LaTeX row-break spacing `\\[4pt]` / `\\[0.5em]` so KaTeX `aligned`/`cases`/`matrix` never rejects units
    .replace(/\\\\\s*\[[^\]]*\]/g, "\\\\")
    .replace(/\\implies(?![A-Za-z])/g, "\\Longrightarrow")
    .replace(/\\impliedby(?![A-Za-z])/g, "\\Longleftarrow")
    .replace(/\\iff(?![A-Za-z])/g, "\\Longleftrightarrow")
    .replace(/\\dd(?![A-Za-z])/g, "\\mathrm{d}")
    .replace(/\\Tr(?![A-Za-z])/g, "\\mathrm{Tr}")
    .replace(/\\Re(?![A-Za-z])/g, "\\mathrm{Re}")
    .replace(/\\Im(?![A-Za-z])/g, "\\mathrm{Im}")
    .replace(/\\operatorname\*?\{([^}]+)\}/g, "\\mathrm{$1}")
    .replace(/\\abs\{([^{}]+)\}/g, "\\left|$1\\right|")
    .replace(/\\norm\{([^{}]+)\}/g, "\\left\\|$1\\right\\|")
    .replace(/\\ket\{([^{}]+)\}/g, "\\left|$1\\right\\rangle")
    .replace(/\\bra\{([^{}]+)\}/g, "\\left\\langle$1\\right|")
    .replace(/\\substack\{([^{}]+)\}/g, "\\begin{matrix}$1\\end{matrix}")
    // Convert accidental Python `**` power syntax inside math expressions into `^{...}`
    .replace(/([A-Za-z0-9_)\]}])\*\*([A-Za-z0-9_]+)/g, "$1^{$2}");

  for (const [pat, rep] of _UNICODE_TO_TEX_MAP) {
    t = t.replace(pat, rep);
  }
  // Auto-wrap any bare CJK / Chinese runs (not already inside `\text{...}`) in `\text{...}` so KaTeX never errors on Chinese annotations!
  t = t.replace(/(\\text\{[^{}]*\})|([\u4e00-\u9fff\uff00-\uffef]+)/g, (m, alreadyText, bareCjk) =>
    alreadyText ? alreadyText : `\\text{${bareCjk}}`
  );
  return t;
}

function _extractCleanMathML(katexOutput, displayMode) {
  const m = katexOutput.match(/<math>([\s\S]*?)<\/math>/);
  if (!m) return null;
  let inner = m[1].replace(/<annotation[\s\S]*?<\/annotation>/g, "");
  const sem = inner.match(/^\s*<semantics>([\s\S]*?)<\/semantics>\s*$/);
  if (sem) inner = sem[1];
  // Fix KaTeX 0.10 nested `<mtext><mi>...</mi><mtext> </mtext></mtext>` into valid W3C MathML Core `<mtext>text</mtext>`
  inner = inner.replace(/<mtext>([\s\u00a0]+)<\/mtext>/g, "\u00a0");
  inner = inner.replace(/<mtext>([\s\S]*?)<\/mtext>/g, (_, body) => `<mtext>${body.replace(/<[^>]+>/g, "")}</mtext>`);
  // Prevent plain `f(x)` / `[V]` delimiters (which lack `fence="true"`) from stretching vertically to match sibling `<mfrac>`!
  inner = inner.replace(/<mo>([()[\]|])<\/mo>/g, '<mo stretchy="false">$1</mo>');
  const disp = displayMode ? "block" : "inline";
  const cls = displayMode ? "math-mml-block" : "math-mml-inline";
  return `<math xmlns="http://www.w3.org/1998/Math/MathML" display="${disp}" class="${cls}">${inner}</math>`;
}

function _fallbackTypographicMath(rawTex, displayMode) {
  let m = escapeHtml(String(rawTex ?? "").trim())
    .replace(/\\(?:Longrightarrow|implies)(?![A-Za-z])/g, "⟹")
    .replace(/\\(?:Longleftrightarrow|iff)(?![A-Za-z])/g, "⟺")
    .replace(/\\to(?![A-Za-z])/g, "→")
    .replace(/\\mapsto(?![A-Za-z])/g, "↦")
    .replace(/\\infty(?![A-Za-z])/g, "∞")
    .replace(/\\partial(?![A-Za-z])/g, "∂")
    .replace(/\\nabla(?![A-Za-z])/g, "∇")
    .replace(/\\forall(?![A-Za-z])/g, "∀")
    .replace(/\\exists(?![A-Za-z])/g, "∃")
    .replace(/\\in(?![A-Za-z])/g, "∈")
    .replace(/\\le(?![A-Za-z])/g, "≤")
    .replace(/\\ge(?![A-Za-z])/g, "≥")
    .replace(/\\neq(?![A-Za-z])/g, "≠")
    .replace(/\\approx(?![A-Za-z])/g, "≈")
    .replace(/\\sim(?![A-Za-z])/g, "~")
    .replace(/\\propto(?![A-Za-z])/g, "∝")
    .replace(/\\pm(?![A-Za-z])/g, "±")
    .replace(/\\times(?![A-Za-z])/g, "×")
    .replace(/\\cdot(?![A-Za-z])/g, "·")
    .replace(/\\sum(?![A-Za-z])/g, "∑")
    .replace(/\\prod(?![A-Za-z])/g, "∏")
    .replace(/\\int(?![A-Za-z])/g, "∫")
    .replace(/\\hbar(?![A-Za-z])/g, "ℏ")
    .replace(/\\mathbb\{R\}/g, "ℝ")
    .replace(/\\left([(\[{|])/g, "$1")
    .replace(/\\right([)\]}|])/g, "$1")
    .replace(/\\(?:mathrm|text|mathbf|mathcal)\{([^{}]+)\}/g, "$1")
    .replace(/\\,/g, " ")
    .replace(/\\%/g, "%");
  // Resolve nested \frac{A}{B} from inside out
  for (let pass = 0; pass < 3; pass++) {
    m = m.replace(/\\frac\{([^{}]+)\}\{([^{}]+)\}/g, "($1)/($2)");
    m = m.replace(/\\sqrt\{([^{}]+)\}/g, "√($1)");
  }
  m = m
    .replace(/_\{([^{}]+)\}/g, "<sub>$1</sub>")
    .replace(/_([A-Za-z0-9]+)/g, "<sub>$1</sub>")
    .replace(/\^\{([^{}]+)\}/g, "<sup>$1</sup>")
    .replace(/\^([A-Za-z0-9*+\-]+)/g, "<sup>$1</sup>");
  return displayMode
    ? `<div class="math-block-wrap"><span class="math-inline">${m}</span></div>`
    : `<span class="math-inline">${m}</span>`;
}

function renderTexToMathML(rawTex, displayMode = false) {
  const cleaned = String(rawTex ?? "").trim();
  if (!cleaned) return "";
  if (typeof window !== "undefined" && window.katex && typeof window.katex.renderToString === "function") {
    const norm = normalizeTexForKatex(cleaned);
    try {
      const out = window.katex.renderToString(norm, {
        displayMode: Boolean(displayMode),
        throwOnError: true,
        strict: false,
      });
      const mml = _extractCleanMathML(out, displayMode);
      if (mml) return mml;
    } catch (_) {
      // Mid-stream SSE auto-repair: balance unclosed `{` braces during live token streaming
      let depth = 0;
      for (let i = 0; i < norm.length; i++) {
        if (norm[i] === "\\" && i + 1 < norm.length) {
          i++;
          continue;
        }
        if (norm[i] === "{") depth++;
        else if (norm[i] === "}" && depth > 0) depth--;
      }
      if (depth > 0 && depth <= 6) {
        try {
          const patched = norm.replace(/\\[A-Za-z]*$/, "") + "}".repeat(depth);
          const out2 = window.katex.renderToString(patched, {
            displayMode: Boolean(displayMode),
            throwOnError: true,
            strict: false,
          });
          const mml2 = _extractCleanMathML(out2, displayMode);
          if (mml2) return mml2;
        } catch (_2) {}
      }
    }
  }
  return _fallbackTypographicMath(cleaned, displayMode);
}

function renderSimpleMarkdown(md) {
  if (!md) return "";
  const codeBlocks = [];
  const mathBlocks = [];

  // 1. Protect fenced code blocks FIRST so `$` inside code is never altered
  let text = String(md).replace(/```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const idx = codeBlocks.length;
    const body = lang.startsWith("lean") ? highlightLean(code) : escapeHtml(code);
    codeBlocks.push(`<pre><code>${body}</code></pre>`);
    return `\n@@CODEBLOCK_${idx}@@\n`;
  });

  // 2. Extract multi-line & single-line display math blocks (`$$...$$`, `\[...\]`, `\begin{align/equation...}`) BEFORE line splitting!
  const pushMathBlock = (tex) => {
    const idx = mathBlocks.length;
    mathBlocks.push(`<div class="math-block-wrap">${renderTexToMathML(tex, true)}</div>`);
    return `\n@@MATHBLOCK_${idx}@@\n`;
  };

  text = text.replace(/\$\$([\s\S]+?)\$\$/g, (_, tex) => pushMathBlock(tex));
  text = text.replace(/(?<!\\)\\\[([\s\S]+?)\\\]/g, (_, tex) => pushMathBlock(tex));
  text = text.replace(
    /\\begin\{(equation\*?|align\*?|aligned|gather\*?|gathered|multline\*?)\}([\s\S]+?)\\end\{\1\}/g,
    (full) => pushMathBlock(full)
  );
  // Live SSE streaming guard: handle an unclosed trailing `$$ ...` at the end of stream
  text = text.replace(/\$\$([^$]{2,})$/g, (_, partialTex) => pushMathBlock(partialTex));

  // 3. Parse block-level Markdown (headings, tables, blockquotes, nested/ordered/unordered lists, paragraphs)
  const lines = text.split("\n");
  const out = [];
  let listType = null; // "ul" | "ol" | null
  let tableRows = [];

  const closeList = () => {
    if (listType) {
      out.push(`</${listType}>`);
      listType = null;
    }
  };

  const flushTable = () => {
    if (!tableRows.length) return;
    const parsedRows = tableRows.map((r) =>
      r
        .trim()
        .replace(/^\|/, "")
        .replace(/\|$/, "")
        .split("|")
        .map((c) => c.trim())
    );
    tableRows = [];
    if (parsedRows.length >= 2 && parsedRows[1].every((c) => /^:?-{2,}:?$/.test(c))) {
      const headHtml = parsedRows[0].map((c) => `<th>${inlineFormat(c)}</th>`).join("");
      const bodyHtml = parsedRows
        .slice(2)
        .map((row) => `<tr>${row.map((c) => `<td>${inlineFormat(c)}</td>`).join("")}</tr>`)
        .join("");
      out.push(`<div class="md-table-wrap"><table class="md-table"><thead><tr>${headHtml}</tr></thead><tbody>${bodyHtml}</tbody></table></div>`);
    } else {
      parsedRows.forEach((row) => out.push(`<p>${inlineFormat(row.join(" | "))}</p>`));
    }
  };

  for (const raw of lines) {
    const ln = raw.trimEnd();
    const trimmed = ln.trim();

    if (/^@@(?:CODEBLOCK|MATHBLOCK)_\d+@@$/.test(trimmed)) {
      closeList();
      flushTable();
      out.push(trimmed);
      continue;
    }

    // Markdown table rows
    if (trimmed.startsWith("|") && trimmed.endsWith("|") && trimmed.length > 2) {
      closeList();
      tableRows.push(trimmed);
      continue;
    } else if (tableRows.length) {
      flushTable();
    }

    if (trimmed === "") {
      closeList();
      continue;
    }
    if (/^(?:---|\*\*\*|___)\s*$/.test(trimmed)) {
      closeList();
      out.push("<hr class=\"md-hr\" />");
      continue;
    }
    const hMatch = trimmed.match(/^(#{1,4})\s+(.+)$/);
    if (hMatch) {
      closeList();
      const lvl = Math.min(4, Math.max(3, hMatch[1].length + 1));
      out.push(`<h${lvl}>${inlineFormat(hMatch[2])}</h${lvl}>`);
      continue;
    }
    const ulMatch = ln.match(/^\s*[-*+]\s+(.+)$/);
    if (ulMatch) {
      if (listType !== "ul") {
        closeList();
        out.push("<ul>");
        listType = "ul";
      }
      out.push(`<li>${inlineFormat(ulMatch[1])}</li>`);
      continue;
    }
    const olMatch = ln.match(/^\s*(\d+)\.\s+(.+)$/);
    if (olMatch) {
      if (listType !== "ol") {
        closeList();
        out.push(`<ol start="${Number(olMatch[1]) || 1}">`);
        listType = "ol";
      }
      out.push(`<li value="${Number(olMatch[1]) || 1}">${inlineFormat(olMatch[2])}</li>`);
      continue;
    }
    if (trimmed.startsWith("> ")) {
      closeList();
      out.push(`<div class="verify-banner ok">${inlineFormat(trimmed.slice(2))}</div>`);
      continue;
    }
    closeList();
    out.push(`<p>${inlineFormat(trimmed)}</p>`);
  }
  closeList();
  flushTable();

  let html = out.join("\n");
  mathBlocks.forEach((blk, idx) => {
    html = html.replace(`@@MATHBLOCK_${idx}@@`, () => blk);
  });
  codeBlocks.forEach((blk, idx) => {
    html = html.replace(`@@CODEBLOCK_${idx}@@`, () => blk);
  });
  return html;
}

function inlineFormat(s) {
  if (!s) return "";
  const codeSpans = [];
  const mathSpans = [];

  // 1. Extract inline backtick code spans FIRST
  let work = String(s).replace(/`([^`\n]+)`/g, (_, code) => {
    const idx = codeSpans.length;
    codeSpans.push(`<code>${escapeHtml(code)}</code>`);
    return `@@ICODE_${idx}@@`;
  });

  // 2. Extract inline LaTeX `\(...\)` and `$...$` BEFORE HTML escaping & BEFORE `*italic*` / `**bold**`!
  work = work.replace(/\\\((.+?)\\\)/g, (_, tex) => {
    const idx = mathSpans.length;
    mathSpans.push(`<span class="math-inline-wrap">${renderTexToMathML(tex, false)}</span>`);
    return `@@IMATH_${idx}@@`;
  });

  work = work.replace(/(^|[^\\$])\$((?:\\.|[^$\\\n])+?)\$(?!\$)/g, (full, prefix, inner) => {
    // Follow Pandoc/TeX delimiter rule: `$expr$` must not have leading or trailing space (avoids `$50 and $80` currency)
    if (/^\s/.test(inner) || /\s$/.test(inner)) return full;
    const idx = mathSpans.length;
    mathSpans.push(`<span class="math-inline-wrap">${renderTexToMathML(inner, false)}</span>`);
    return `${prefix}@@IMATH_${idx}@@`;
  });

  // 3. Escape remaining plain text and format bold, italic, and links safely
  let out = escapeHtml(work);
  out = out.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  out = out.replace(/(^|[^*])\*([^*\n]+)\*/g, "$1<em>$2</em>");
  out = out.replace(
    /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
    '<a href="$2" target="_blank" rel="noopener" style="color:var(--accent);text-decoration:underline;">$1</a>'
  );

  // 4. Restore protected math and code spans (use callback to avoid `$` special pattern expansion!)
  mathSpans.forEach((sp, idx) => {
    out = out.replace(`@@IMATH_${idx}@@`, () => sp);
  });
  codeSpans.forEach((sp, idx) => {
    out = out.replace(`@@ICODE_${idx}@@`, () => sp);
  });
  return out;
}

function highlightLean(code) {
  const escaped = escapeHtml(code);
  return escaped
    .replace(/(--.*$)/gm, '<span class="cm-lean">$1</span>')
    .replace(
      /\b(import|namespace|end|structure|noncomputable|def|theorem|lemma|by|have|intro|refine|constructor|rw|apply|exact|cases|rfl|positivity|nlinarith|linarith|norm_num|set_option)\b/g,
      '<span class="kw-lean">$1</span>'
    )
    .replace(
      /\b(ℝ|Prop|Type|Nonempty|Function\.Surjective|StrictMonoOn|StrictAntiOn|IsLocalMin|Filter\.Tendsto|Set\.Ici|Set\.Ioi)\b/g,
      '<span class="ty-lean">$1</span>'
    );
}

/* ============================================================================
   Bootstrap & Status Chrome
   ============================================================================ */
async function bootstrap() {
  const savedTheme = localStorage.getItem("scidiscovery_theme");
  if (savedTheme === "dark" || savedTheme === "light") {
    document.documentElement.dataset.theme = savedTheme;
  }

  const resp = await fetch(`/api/bootstrap?_t=${Date.now()}`, { cache: "no-store" });
  const data = await resp.json();
  if (!data.ok) return;
  state.engine = data.engine;
  state.router = data.router;
  state.samples = data.samples;
  if (data.client_version) {
    state.clientVersion = data.client_version;
    if (!state.loadedBuildId) {
      state.loadedBuildId = data.client_version.build_id;
    }
    state.latestDiskVersion = data.client_version;
  }
  syncPendingFromRouter();
  renderChrome();
  startVersionHeartbeat();

  // Restore draft prompt & show post-refresh confirmation toast if triggered by version refresh badge
  try {
    const savedDraft = sessionStorage.getItem("scidiscovery_draft_prompt");
    if (savedDraft !== null) {
      sessionStorage.removeItem("scidiscovery_draft_prompt");
      if (savedDraft && $("#composer-input") && !$("#composer-input").value) {
        $("#composer-input").value = savedDraft;
      }
    }
    const refreshedBuild = sessionStorage.getItem("scidiscovery_refreshed_build");
    if (refreshedBuild) {
      sessionStorage.removeItem("scidiscovery_refreshed_build");
      const cv = state.clientVersion || {};
      showVersionToast(
        `已刷新至最新版本 v${cv.version || "2.6.0"} · #${(cv.build_id || refreshedBuild).slice(0, 7)}${cv.updated_hm ? ` (更新于 ${cv.updated_hm})` : ""}`
      );
      const cleanParams = new URLSearchParams(window.location.search);
      if (cleanParams.has("v") || cleanParams.has("_ts")) {
        cleanParams.delete("v");
        cleanParams.delete("_ts");
        const q = cleanParams.toString();
        window.history.replaceState(null, "", window.location.pathname + (q ? `?${q}` : ""));
      }
    }
  } catch (_) {}

  const params = new URLSearchParams(window.location.search);
  if (params.get("expand") === "1") state.lectureExpandAll = true;
  if (params.get("llang")) state.lectureLang = params.get("llang");
  if (params.get("mac") === "1") {
    document.documentElement.classList.add("is-mac-app");
    const sp = $("#mac-traffic-spacer");
    if (sp && !sp.dataset.dots) {
      sp.dataset.dots = "1";
      sp.innerHTML = `<div style="display:flex;gap:8px;padding:13px 0 0 16px;">
        <span style="width:12px;height:12px;border-radius:50%;background:#FF5F57;border:0.5px solid rgba(0,0,0,0.12);"></span>
        <span style="width:12px;height:12px;border-radius:50%;background:#FEBC2E;border:0.5px solid rgba(0,0,0,0.12);"></span>
        <span style="width:12px;height:12px;border-radius:50%;background:#28C840;border:0.5px solid rgba(0,0,0,0.12);"></span>
      </div>`;
    }
  }
  const demo = params.get("demo");
  if (demo === "router" && !state._demoRan) {
    state._demoRan = true;
    openRouterModal("tab-routing");
  } else if (demo === "providers" && !state._demoRan) {
    state._demoRan = true;
    openRouterModal("tab-providers");
  } else if (demo === "p0" && !state._demoRan) {
    state._demoRan = true;
    runP0Demo();
  } else if (demo === "lecture" && !state._demoRan) {
    state._demoRan = true;
    runBilingualLectureDemo();
  } else if (demo === "openquantum" && !state._demoRan) {
    state._demoRan = true;
    $("#composer-input").value = "将openquantumsystem的数学推导写出可展开的演算讲义";
    sendPrompt();
  } else if (demo === "compass" && !state._demoRan) {
    state._demoRan = true;
    $("#compass-scope-bar").classList.remove("hidden");
    $("#run-mode-select").value = "compass";
    runProblemCompassDemo("life_sciences_llps_noise").then(() => {
      if (params.get("scroll") === "cards") {
        const cardEl = document.querySelector(".compass-topic-card");
        if (cardEl) cardEl.scrollIntoView({ block: "start" });
      }
    });
  } else if (demo === "compass_phys" && !state._demoRan) {
    state._demoRan = true;
    $("#compass-scope-bar").classList.remove("hidden");
    $("#run-mode-select").value = "compass";
    runProblemCompassDemo("experimental_physics_kagome_hall");
  }
}

function syncPendingFromRouter() {
  if (!state.router) return;
  state.pendingEdits = {
    active_preset: state.router.active_preset,
    providers: JSON.parse(JSON.stringify(state.router.providers)),
    role_routing: JSON.parse(JSON.stringify(state.router.role_routing)),
    token_governor: JSON.parse(JSON.stringify(state.router.token_governor)),
  };
}

function renderChrome() {
  const eng = state.engine;
  const rtr = state.router;
  if (!eng || !rtr) return;

  // 1. Lean readiness & TCB pill
  const leanPill = $("#lean-ready-pill");
  leanPill.textContent = eng.lean_ready
    ? `Lean 4 + Mathlib4 就绪 · ${eng.tcb_files_locked} TCB 锁定`
    : "Lean 4 未就绪";
  $("#tcb-badge-mini").textContent = `${eng.tcb_files_locked} SHA`;
  if ($("#footnote-tcb-count")) {
    $("#footnote-tcb-count").textContent = String(eng.tcb_files_locked);
  }
  renderVersionBadge();

  // 2. SciDiscovery Verified Theories Sidebar List
  const tList = $("#theories-list");
  tList.innerHTML = "";
  (eng.committed_theories || []).forEach((th) => {
    const btn = document.createElement("button");
    btn.className = "nav-item";
    btn.title = `${th.name}.lean (${th.lines} lines, ${th.theorems} theorems)`;
    btn.innerHTML = `
      <span class="nav-dot dot-green"></span>
      <span class="nav-item-text">${escapeHtml(th.name)}</span>
      <span class="nav-tag">${th.theorems} thm</span>
    `;
    btn.addEventListener("click", () => openCommittedTheory(th.name));
    tList.appendChild(btn);
  });

  // 3. Topbar 4-Role Routing Strip
  const roleShort = {
    lead_curator: "总控/P0",
    extractor_search: "抽取",
    critic_unifier: "双盲评审",
    lean_prover: "Lean证明",
  };
  const strip = $("#routing-strip");
  strip.innerHTML = "";
  Object.entries(roleShort).forEach(([rid, label]) => {
    const rc = rtr.role_routing[rid] || {};
    const prov = rtr.providers[rc.provider] || {};
    const shortModel = String(rc.model || "").split("/").pop();
    const chip = document.createElement("span");
    chip.className = "route-chip";
    chip.innerHTML = `${escapeHtml(label)}: <strong>${escapeHtml(prov.badge || rc.provider)}</strong> · ${escapeHtml(shortModel)}`;
    strip.appendChild(chip);
  });

  // 4. Sidebar Provider Badges & Token Counters
  const pBox = $("#sidebar-provider-pills");
  pBox.innerHTML = "";
  const usedProvs = new Set(Object.values(rtr.role_routing).map((r) => r.provider));
  Object.values(rtr.providers).forEach((p) => {
    if (!usedProvs.has(p.id) && !p.has_key) return;
    const sp = document.createElement("span");
    sp.className = `mini-pill ${p.has_key ? "ready" : ""}`;
    sp.textContent = `${p.badge || p.name}${p.has_key ? " ✓" : ""}`;
    pBox.appendChild(sp);
  });

  const badgesActive = Array.from(usedProvs)
    .map((pid) => (rtr.providers[pid] || {}).badge || pid)
    .join(" · ");
  $("#active-route-summary").textContent = badgesActive || "配置模型路由";

  const totals = (rtr.ledger && rtr.ledger.totals) || {};
  $("#sidebar-token-count").textContent = `${(totals.total_tokens || 0).toLocaleString()} tok`;
  $("#sidebar-zero-tok-count").textContent = `${totals.zero_token_deterministic_gates || 0} 次 0-Tok 门禁`;

  // Sync live counters to native macOS menu-bar NSStatusItem if running inside SciDiscovery.app
  postMacBridge({
    action: "updateStatusBar",
    tokens: totals.total_tokens || 0,
    zeroTokenGates: totals.zero_token_deterministic_gates || 0,
  });
}

/* ============================================================================
   Live Version-Refresh Badge, Disk Update Detector & Hot-Reload Trigger
   ============================================================================ */
function renderVersionBadge() {
  const topBtn = $("#btn-version-refresh");
  const sideBtn = $("#btn-sidebar-ver-refresh");
  if (!topBtn) return;

  const live = state.latestDiskVersion || state.clientVersion;
  if (!live) return;

  const semver = live.version || "2.6.0";
  const diskHash = String(live.build_id || "").slice(0, 6) || "latest";
  const loadedHash = String(state.loadedBuildId || diskHash).slice(0, 6);
  const hasUpdate = Boolean(
    (state.loadedBuildId && live.build_id && live.build_id !== state.loadedBuildId) ||
      live.backend_needs_restart
  );

  topBtn.classList.toggle("has-update", hasUpdate);
  if (sideBtn) sideBtn.classList.toggle("has-update", hasUpdate);

  if (hasUpdate) {
    $("#ver-badge-label").textContent = "发现新版本";
    $("#ver-badge-hash").textContent = `#${diskHash}`;
    topBtn.title =
      `检测到磁盘代码已更新 (#${loadedHash} → #${diskHash}` +
      `${live.latest_file ? ` · ${live.latest_file}` : ""}) — 点击一键热重载前后端并刷新界面 (⌘R)`;
    if (sideBtn) {
      $("#sidebar-ver-text").textContent = `v${semver} · 有新版本`;
      $("#sidebar-ver-hash").textContent = `#${diskHash}`;
      sideBtn.title = topBtn.title;
    }
  } else {
    $("#ver-badge-label").textContent = "刷新版本";
    $("#ver-badge-hash").textContent = `v${semver} · #${diskHash}`;
    topBtn.title =
      `当前版本 v${semver} (${live.engine_version || "2.6.0-dual-gear"}) · 构建 #${diskHash}` +
      `${live.updated_at ? ` · 最近同步 ${live.updated_at}` : ""}\n` +
      `点击刷新最新界面与配置 (⌘R · 按住 Shift 点击可强制重启 Python 引擎进程)`;
    if (sideBtn) {
      $("#sidebar-ver-text").textContent = `v${semver} · Lean 4`;
      $("#sidebar-ver-hash").textContent = `#${diskHash}`;
      sideBtn.title = topBtn.title;
    }
  }
}

async function pollDiskVersion() {
  try {
    const resp = await fetch(`/api/version?_t=${Date.now()}`, { cache: "no-store" });
    if (!resp.ok) return;
    const info = await resp.json();
    if (info && info.ok) {
      state.latestDiskVersion = info;
      renderVersionBadge();
    }
  } catch (_) {}
}

function startVersionHeartbeat() {
  if (state.versionPollTimer) return;
  state.versionPollTimer = setInterval(() => {
    if (!document.hidden) pollDiskVersion();
  }, 12000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) pollDiskVersion();
  });
  window.addEventListener("focus", () => pollDiskVersion());
}

function showVersionToast(message) {
  const el = $("#version-toast");
  if (!el) return;
  el.innerHTML = `<span class="toast-dot"></span><span>${escapeHtml(message)}</span>`;
  el.classList.remove("hidden");
  clearTimeout(showVersionToast._timer);
  showVersionToast._timer = setTimeout(() => {
    el.classList.add("hidden");
  }, 3200);
}

async function triggerVersionRefresh(forceBackendRestart = false) {
  const topBtn = $("#btn-version-refresh");
  const sideBtn = $("#btn-sidebar-ver-refresh");
  if (topBtn && topBtn.classList.contains("is-refreshing")) return;

  if (topBtn) {
    topBtn.classList.remove("has-update");
    topBtn.classList.add("is-refreshing");
  }
  if (sideBtn) {
    sideBtn.classList.remove("has-update");
    sideBtn.classList.add("is-refreshing");
  }
  if ($("#ver-badge-label")) {
    $("#ver-badge-label").textContent = forceBackendRestart ? "重启引擎…" : "正在刷新…";
  }

  try {
    const draft = ($("#composer-input") && $("#composer-input").value) || "";
    if (draft) sessionStorage.setItem("scidiscovery_draft_prompt", draft);
  } catch (_) {}

  let targetBuild = (state.latestDiskVersion && state.latestDiskVersion.build_id) || `${Date.now()}`;
  let restartingBackend = false;

  try {
    const resp = await fetch("/api/reload-version", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ force_restart: Boolean(forceBackendRestart) }),
    });
    if (resp.ok) {
      const data = await resp.json();
      if (data.build_id) targetBuild = data.build_id;
      restartingBackend = Boolean(data.restarting_backend);
    }
  } catch (_) {}

  if (restartingBackend) {
    await new Promise((r) => setTimeout(r, 240));
    for (let i = 0; i < 25; i++) {
      try {
        const ping = await fetch(`/api/version?_t=${Date.now()}`, { cache: "no-store" });
        if (ping.ok) {
          const vData = await ping.json();
          if (vData && vData.ok && !vData.backend_needs_restart) {
            targetBuild = vData.build_id || targetBuild;
            break;
          }
        }
      } catch (_) {}
      await new Promise((r) => setTimeout(r, 150));
    }
  }

  try {
    sessionStorage.setItem("scidiscovery_refreshed_build", targetBuild);
  } catch (_) {}

  postMacBridge({ action: "clearWebCache", buildId: targetBuild });

  const nextParams = new URLSearchParams(window.location.search);
  nextParams.set("v", targetBuild);
  nextParams.set("_ts", String(Date.now()).slice(-5));
  window.location.replace(`${window.location.pathname}?${nextParams.toString()}`);
}

function postMacBridge(msg) {
  try {
    if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.macBridge) {
      window.webkit.messageHandlers.macBridge.postMessage(msg);
      return true;
    }
  } catch (_) {}
  return false;
}

function exportActiveArtifact() {
  const art = state.artifacts[state.activeArtifactId];
  if (!art) return;
  let content = "";
  let ext = ".md";
  if (art.lecture && (art.kind === "bilingual_lecture" || state.drawerSubView === "lecture")) {
    content =
      state.lectureLang === "zh"
        ? art.lecture.markdown_zh
        : state.lectureLang === "en"
        ? art.lecture.markdown_en
        : art.lecture.markdown_bilingual;
    ext = `_${state.lectureLang}.md`;
  } else {
    content = art.code || art.markdown || "";
    ext = art.code ? ".lean" : ".md";
  }
  if (!content) return;
  const safeBase = String(art.title || "SciDiscovery_Artifact")
    .replace(/\s*\(.*?\)\s*/g, "")
    .replace(/[^A-Za-z0-9_\-\u4e00-\u9fa5.]+/g, "_");
  const filename = safeBase.endsWith(".lean") || safeBase.endsWith(".md") ? safeBase : `${safeBase}${ext}`;

  // Use native macOS NSSavePanel when running inside SciDiscovery.app
  if (postMacBridge({ action: "saveFile", filename, content })) {
    return;
  }
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

/* ============================================================================
   Conversation Stream & Artifact Drawer Helpers
   ============================================================================ */
function ensureStreamVisible() {
  $("#hero-empty").classList.add("hidden");
  $("#messages-stream").classList.remove("hidden");
}

function appendUserMessage(text) {
  ensureStreamVisible();
  const div = document.createElement("div");
  div.className = "msg-user";
  div.textContent = text;
  $("#messages-stream").appendChild(div);
  scrollBottom();
}

function createAssistantTurn(roleLabel = "SciDiscovery 总控引擎") {
  ensureStreamVisible();
  const wrap = document.createElement("div");
  wrap.className = "msg-assistant";
  wrap.innerHTML = `
    <div class="msg-role-head">
      <span class="role-avatar">∀</span>
      <span>${escapeHtml(roleLabel)}</span>
    </div>
    <div class="stage-steps-box"></div>
    <details class="thinking-details hidden">
      <summary>展开模型深度思考轨迹 (Reasoning Trace)</summary>
      <pre class="thinking-pre"></pre>
    </details>
    <div class="artifacts-box" style="display:flex;flex-direction:column;gap:8px;"></div>
    <div class="msg-prose"></div>
  `;
  $("#messages-stream").appendChild(wrap);
  scrollBottom();
  return {
    root: wrap,
    stagesBox: wrap.querySelector(".stage-steps-box"),
    thinkingDetails: wrap.querySelector(".thinking-details"),
    thinkingPre: wrap.querySelector(".thinking-pre"),
    artifactsBox: wrap.querySelector(".artifacts-box"),
    proseBox: wrap.querySelector(".msg-prose"),
    stageMap: {},
    rawMarkdown: "",
  };
}

function upsertStagePill(turn, stageId, status, label) {
  let el = turn.stageMap[stageId];
  if (!el) {
    el = document.createElement("div");
    turn.stagesBox.appendChild(el);
    turn.stageMap[stageId] = el;
  }
  const icon = status === "completed" ? "✓" : status === "error" ? "✕" : "◌";
  el.className = `stage-pill ${status}`;
  el.innerHTML = `<span class="stage-icon">${icon}</span><span>${escapeHtml(label)}</span>`;
  scrollBottom();
}

function registerAndAppendArtifactCard(turn, art) {
  state.artifacts[art.id] = art;
  const card = document.createElement("div");
  card.className = "artifact-inline-card";
  const iconTxt =
    art.kind === "p0_curation"
      ? "H/O"
      : art.kind === "bilingual_lecture"
      ? "中/EN"
      : art.kind === "problem_compass"
      ? "🧭"
      : "∀";
  card.innerHTML = `
    <div class="artifact-inline-left">
      <div class="artifact-icon-box">${iconTxt}</div>
      <div style="min-width:0;">
        <div class="artifact-inline-title">${escapeHtml(art.title)}</div>
        <div class="artifact-inline-sub">${escapeHtml(art.badge || "点击在右侧面板查看")}</div>
      </div>
    </div>
    <span style="color:var(--accent);font-size:13px;font-weight:600;">查看 →</span>
  `;
  card.addEventListener("click", () => openArtifactInDrawer(art.id));
  turn.artifactsBox.appendChild(card);
  openArtifactInDrawer(art.id);
}

function scrollBottom() {
  const sc = $("#chat-scroll");
  sc.scrollTop = sc.scrollHeight;
}

/* ============================================================================
   Claude-Style Right Slide-Over Artifact & SVG H/O Window Drawer
   ============================================================================ */
function openArtifactInDrawer(artId, preferredSubView = null) {
  const art = state.artifacts[artId];
  if (!art) return;
  state.activeArtifactId = artId;
  if (preferredSubView) {
    state.drawerSubView = preferredSubView;
  } else if (art.kind === "bilingual_lecture") {
    state.drawerSubView = "lecture";
  } else if (art.code && !art.defaultToLecture) {
    state.drawerSubView = "code";
  }
  $("#artifact-drawer").classList.remove("hidden");
  $("#btn-toggle-drawer").classList.remove("hidden");
  $("#drawer-badge").textContent = art.badge || "Artifact";
  $("#drawer-title").textContent = art.title;

  const verifyBtn = $("#btn-verify-drawer-lean");
  const body = $("#drawer-body");
  body.innerHTML = "";

  if (art.kind === "p0_curation") {
    verifyBtn.classList.add("hidden");
    const chartHtml = renderHOEffectiveWindowSVG(art.report, art.raw_scatter || []);
    body.innerHTML = `
      ${chartHtml}
      <div class="msg-prose">${renderSimpleMarkdown(art.markdown)}</div>
    `;
    return;
  }
  if (art.kind === "rsi_inspector") {
    verifyBtn.classList.add("hidden");
    body.innerHTML = art.html;
    return;
  }
  if (art.kind === "problem_compass") {
    verifyBtn.classList.add("hidden");
    body.innerHTML = renderProblemCompassDrawerHTML(art);
    bindProblemCompassDrawerEvents(body, art);
    return;
  }

  // Artifacts with Lean 4 source AND/OR Bilingual Expandable Derivation Lecture!
  const hasCode = Boolean(art.code);
  const hasLecture = Boolean(art.lecture);
  verifyBtn.classList.toggle("hidden", !hasCode);

  let topSwitchHtml = "";
  if (hasLecture) {
    const viewToggle = hasCode
      ? `<div class="seg-group">
           <button type="button" class="seg-btn ${state.drawerSubView === "lecture" ? "active" : ""}" data-dview="lecture">📖 可展开演算讲义</button>
           <button type="button" class="seg-btn ${state.drawerSubView === "code" ? "active" : ""}" data-dview="code">∀ Lean 4 源码</button>
         </div>`
      : `<span class="nav-tag">零跳步 · SymPy / Lean 4 反编译</span>`;

    const langControls =
      state.drawerSubView === "lecture" || !hasCode
        ? `<div style="display:flex;align-items:center;gap:6px;">
             <div class="seg-group">
               <button type="button" class="seg-btn ${state.lectureLang === "bilingual" ? "active" : ""}" data-llang="bilingual">中英对照</button>
               <button type="button" class="seg-btn ${state.lectureLang === "zh" ? "active" : ""}" data-llang="zh">中文</button>
               <button type="button" class="seg-btn ${state.lectureLang === "en" ? "active" : ""}" data-llang="en">English</button>
             </div>
             <button type="button" id="btn-expand-all-steps" class="ghost-pill-btn">${state.lectureExpandAll ? "折叠细节" : "展开全部细节"}</button>
           </div>`
        : "";

    topSwitchHtml = `<div class="lecture-toolbar">${viewToggle}${langControls}</div>`;
  }

  if (hasLecture && (state.drawerSubView === "lecture" || !hasCode)) {
    body.innerHTML = topSwitchHtml + renderBilingualLectureHTML(art.lecture);
    bindLectureDrawerEvents(body, art);
  } else {
    const banner = art.bannerHtml || "";
    body.innerHTML = `
      ${topSwitchHtml}
      <div id="drawer-verify-result">${banner}</div>
      <pre class="code-viewer">${highlightLean(art.code || "")}</pre>
    `;
    bindLectureDrawerEvents(body, art);
  }
}

function renderBilingualLectureHTML(lecture) {
  const lang = state.lectureLang;
  const showZh = lang === "bilingual" || lang === "zh";
  const showEn = lang === "bilingual" || lang === "en";
  const openAttr = state.lectureExpandAll ? "open" : "";

  let html = "";
  if (lecture.governing_equation_latex || lecture.governing_equation) {
    const govMathHtml = lecture.governing_equation_latex
      ? renderTexToMathML(lecture.governing_equation_latex, false)
      : `<code>${escapeHtml(lecture.governing_equation)}</code>`;
    html += `<div class="verify-banner ok lecture-gov-banner"><strong>${showZh ? "主控本构方程" : "Governing Equation"}${lang === "bilingual" ? " / Governing Law" : ""}</strong>: <span class="gov-math-slot">${govMathHtml}</span></div>`;
  }

  (lecture.theorems || []).forEach((thm, tIdx) => {
    const guards = (thm.assumptions || [])
      .map((a) => `<span class="guard-chip" title="${escapeHtml(showZh ? a.zh : a.en)}">${escapeHtml(a.symbol)} : ${escapeHtml(a.condition)}</span>`)
      .join("");

    html += `
      <div class="lecture-thm-block">
        <div class="lecture-thm-head">
          ${showZh ? `<div class="lecture-thm-title">${tIdx + 1}. ${inlineFormat(thm.headline_zh)}</div>` : ""}
          ${showEn ? `<div class="${showZh ? "lecture-thm-title-en" : "lecture-thm-title"}">${!showZh ? `${tIdx + 1}. ` : ""}${inlineFormat(thm.headline_en)}</div>` : ""}
          <div style="margin-top:6px;font-size:12.4px;color:var(--text-secondary);">
            ${showZh ? `<div><span class="lang-tag">中</span>${inlineFormat(thm.summary_zh)}</div>` : ""}
            ${showEn ? `<div style="margin-top:2px;"><span class="lang-tag">EN</span>${inlineFormat(thm.summary_en)}</div>` : ""}
          </div>
          ${guards ? `<div class="lecture-guards-list">${guards}</div>` : ""}
        </div>
    `;

    (thm.backbone_steps || []).forEach((st, sIdx) => {
      const subs = st.scratchpad_substeps || [];
      const mc = st.motivation_card;

      let subsHtml = "";
      if (subs.length) {
        const sumTitle =
          lang === "bilingual"
            ? `⟹ 展开 ${subs.length} 步草稿纸代数细节 / Expand ${subs.length} Scratchpad Sub-steps`
            : showZh
            ? `⟹ 展开 ${subs.length} 步草稿纸代数演算细节`
            : `⟹ Expand ${subs.length} Scratchpad Sub-steps`;
        subsHtml = `
          <details class="step-subdrawer" ${openAttr}>
            <summary>${escapeHtml(sumTitle)}</summary>
            ${subs
              .map(
                (sb) => `
              <div class="substep-item">
                <div class="substep-eq ${sb.eq_latex ? "substep-eq-mathml" : ""}">${sb.eq_latex ? renderTexToMathML(sb.eq_latex, false) : highlightLean(sb.eq || "")}</div>
                ${showZh ? `<div><span class="lang-tag">中</span>${inlineFormat(sb.zh)}</div>` : ""}
                ${showEn ? `<div><span class="lang-tag">EN</span>${inlineFormat(sb.en)}</div>` : ""}
              </div>`
              )
              .join("")}
          </details>`;
      }

      let motHtml = "";
      if (mc) {
        const motTitle =
          lang === "bilingual"
            ? "💡 这一步是怎么想到的？（动机 · 定义域护栏 · 物理图像） / Why This Step?"
            : showZh
            ? "💡 这一步是怎么想到的？（动机 · 护栏 · 物理图像）"
            : "💡 Why This Step? (Motivation · Domain Guard · Physical Picture)";
        motHtml = `
          <details class="step-subdrawer" ${openAttr}>
            <summary>${escapeHtml(motTitle)}</summary>
            <div class="substep-item">
              ${showZh ? `<div><span class="lang-tag">中 · 动机</span>${inlineFormat(mc.why_zh)}</div>` : ""}
              ${showEn ? `<div><span class="lang-tag">EN · Why</span>${inlineFormat(mc.why_en)}</div>` : ""}
            </div>
            <div class="substep-item">
              ${showZh ? `<div><span class="lang-tag">中 · 护栏</span>${inlineFormat(mc.guard_zh)}</div>` : ""}
              ${showEn ? `<div><span class="lang-tag">EN · Guard</span>${inlineFormat(mc.guard_en)}</div>` : ""}
            </div>
            <div class="substep-item">
              ${showZh ? `<div><span class="lang-tag">中 · 物理</span>${inlineFormat(mc.physics_zh)}</div>` : ""}
              ${showEn ? `<div><span class="lang-tag">EN · Physics</span>${inlineFormat(mc.physics_en)}</div>` : ""}
            </div>
          </details>`;
      }

      const calcHtml = st.calc_equivalent_lean
        ? `<details class="step-subdrawer" ${openAttr}>
             <summary>${showZh ? "∀ 查看等价透明 Lean 4 calc 逐步证明代码" : "∀ View Explicit Lean 4 calc Chain"}</summary>
             <pre class="code-viewer" style="margin-top:8px;">${highlightLean(st.calc_equivalent_lean)}</pre>
           </details>`
        : "";

      html += `
        <div class="lecture-step-card">
          <div class="step-card-top">
            <span class="step-num-badge">${escapeHtml(st.step_badge)}</span>
            <button type="button" class="ghost-pill-btn btn-ask-step" data-t="${tIdx}" data-s="${sIdx}">
              ${lang === "en" ? "💬 Explain & Plug Numbers" : "💬 追问此步 · 数值验算"}
            </button>
          </div>
          ${showZh ? `<div class="step-title-zh">${inlineFormat(st.title_zh)}</div>` : ""}
          ${showEn ? `<div class="${showZh ? "step-title-en" : "step-title-zh"}">${inlineFormat(st.title_en)}</div>` : ""}
          <div class="step-eq-box ${st.formula_latex ? "step-eq-mathml" : ""}">${
            st.formula_latex
              ? renderTexToMathML(st.formula_latex, true) +
                (st.lean_snippet ? `<div class="step-eq-lean-sub">-- Lean 4: ${highlightLean(st.lean_snippet)}</div>` : "")
              : highlightLean(st.formula_transition || "") +
                (st.lean_snippet ? `\n<span class="cm-lean">-- Lean 4:</span> ${highlightLean(st.lean_snippet)}` : "")
          }</div>

          <div class="step-grid-explain">
            <div class="bilingual-row">
              ${showZh ? `<div><span class="lang-tag">中 · 依据</span>${inlineFormat(st.rule_zh)}</div>` : ""}
              ${showEn ? `<div style="${showZh ? "margin-top:4px;color:var(--text-secondary);" : ""}"><span class="lang-tag">EN · Rule</span>${inlineFormat(st.rule_en)}</div>` : ""}
            </div>
            <div class="bilingual-row">
              ${showZh ? `<div><span class="lang-tag">中 · 物理直觉</span>${inlineFormat(st.intuition_zh)}</div>` : ""}
              ${showEn ? `<div style="${showZh ? "margin-top:4px;color:var(--text-secondary);" : ""}"><span class="lang-tag">EN · Intuition</span>${inlineFormat(st.intuition_en)}</div>` : ""}
            </div>
          </div>
          ${subsHtml}
          ${motHtml}
          ${calcHtml}
          <div class="ask-step-slot"></div>
        </div>
      `;
    });

    html += `</div>`;
  });
  return html;
}

function bindLectureDrawerEvents(container, art) {
  container.querySelectorAll("[data-dview]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.drawerSubView = btn.dataset.dview;
      openArtifactInDrawer(art.id, state.drawerSubView);
    });
  });
  container.querySelectorAll("[data-llang]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.lectureLang = btn.dataset.llang;
      openArtifactInDrawer(art.id, "lecture");
    });
  });
  const expBtn = container.querySelector("#btn-expand-all-steps");
  if (expBtn) {
    expBtn.addEventListener("click", () => {
      state.lectureExpandAll = !state.lectureExpandAll;
      openArtifactInDrawer(art.id, "lecture");
    });
  }
  container.querySelectorAll(".btn-ask-step").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const tIdx = Number(btn.dataset.t);
      const sIdx = Number(btn.dataset.s);
      const step = ((art.lecture.theorems[tIdx] || {}).backbone_steps || [])[sIdx];
      if (!step) return;
      const slot = btn.closest(".lecture-step-card").querySelector(".ask-step-slot");
      slot.innerHTML = `<div class="ask-step-box">正在生成中英双语草稿纸细化与具体数值代入验算 / Computing bilingual numerical spot-check…</div>`;
      try {
        const resp = await fetch("/api/explain-step", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            step,
            governing_equation: art.lecture.governing_equation || "",
          }),
        });
        const res = await resp.json();
        slot.innerHTML = `<div class="ask-step-box"><div class="msg-prose">${renderSimpleMarkdown(res.explanation_md || "")}</div></div>`;
        await bootstrap();
      } catch (e) {
        slot.innerHTML = `<div class="verify-banner err">${escapeHtml(e.message)}</div>`;
      }
    });
  });
}

function renderHOEffectiveWindowSVG(rep, rawScatter) {
  const ew = rep.effective_physical_window || {};
  const curated = rep.curated_empirical_dataset || [];
  if (!curated.length) return "";

  const xm = rep.selected_roles.independent_control_x;
  const ym = rep.selected_roles.observable_y;

  const allX = [...rawScatter.map((p) => p.x), ...curated.map((p) => p.x_value)];
  const effMaxY = Math.max(...curated.map((p) => p.y_value + (p.sigma_y || 0)));
  const effMinY = Math.min(0, ...curated.map((p) => p.y_value - (p.sigma_y || 0)));
  // Cap Y scale at 1.28x effective physical ceiling so a 9999 uV cosmic-ray spike doesn't crush the curve!
  const yPlotCeiling = effMaxY > 0 ? effMaxY * 1.25 : 1.0;
  const yPlotFloor = effMinY;
  const xMin = Math.min(...allX);
  const xMax = Math.max(...allX);

  const W = 540, H = 235, padL = 54, padR = 20, padT = 22, padB = 36;
  const pw = W - padL - padR;
  const ph = H - padT - padB;
  const sx = (x) => padL + ((x - xMin) / Math.max(1e-18, xMax - xMin)) * pw;
  const sy = (y) => padT + ph - ((Math.min(yPlotCeiling, Math.max(yPlotFloor, y)) - yPlotFloor) / Math.max(1e-18, yPlotCeiling - yPlotFloor)) * ph;

  const effX0 = sx(ew.x_effective_physical_range[0]);
  const effX1 = sx(ew.x_effective_physical_range[1]);
  const snrX = sx(ew.x_above_noise_floor_onset);

  // Polyline across curated effective window points
  const polyPts = curated.map((p) => `${sx(p.x_value).toFixed(1)},${sy(p.y_value).toFixed(1)}`).join(" ");

  let quarantinedMarks = "";
  rawScatter.filter((p) => p.quarantined).forEach((p) => {
    const cx = sx(p.x).toFixed(1);
    const isOffScaleSpike = p.y > yPlotCeiling;
    const cy = isOffScaleSpike ? (padT + 8).toFixed(1) : sy(p.y).toFixed(1);
    quarantinedMarks += isOffScaleSpike
      ? `<g><polygon points="${cx},${padT + 2} ${Number(cx) - 5},${padT + 12} ${Number(cx) + 5},${padT + 12}" fill="#B84A39"/><title>已剔除单点尖峰 (${p.reason}): y=${p.y.toExponential(3)}</title></g>`
      : `<g stroke="#B84A39" stroke-width="1.6"><line x1="${ cx - 3.5 }" y1="${ cy - 3.5 }" x2="${ Number(cx) + 3.5 }" y2="${ Number(cy) + 3.5 }"/><line x1="${ cx - 3.5 }" y1="${ Number(cy) + 3.5 }" x2="${ Number(cx) + 3.5 }" y2="${ cy - 3.5 }"/><title>已剥离 (${p.reason})</title></g>`;
  });

  let curatedMarks = "";
  curated.forEach((p) => {
    const cx = sx(p.x_value).toFixed(1);
    const cy = sy(p.y_value).toFixed(1);
    const yTop = sy(p.y_value + p.sigma_y).toFixed(1);
    const yBot = sy(p.y_value - p.sigma_y).toFixed(1);
    curatedMarks += `
      <g>
        <line x1="${cx}" y1="${yTop}" x2="${cx}" y2="${yBot}" stroke="#1E6B4E" stroke-width="1.3" opacity="0.7"/>
        <circle cx="${cx}" cy="${cy}" r="3.6" fill="#1E6B4E" stroke="#FFFFFF" stroke-width="1.1"/>
        <title>x=${p.x_value}, y=${p.y_value} ± ${p.sigma_y}</title>
      </g>`;
  });

  return `
    <div class="ho-chart-card">
      <div class="ho-chart-header">
        <span>H → O 有效物理建模窗口诊断图 (${escapeHtml(xm.canonical_symbol)} [${escapeHtml(xm.canonical_si_unit)}] → ${escapeHtml(ym.canonical_symbol)} [${escapeHtml(ym.canonical_si_unit)}])</span>
        <div class="ho-legend">
          <span><strong style="color:#1E6B4E;">●</strong> 有效物理区间</span>
          <span><strong style="color:#B84A39;">✕ / ▲</strong> 剥离削顶·漂移·尖峰</span>
        </div>
      </div>
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="auto" style="display:block;">
        <!-- Green Effective Physical Window Band -->
        <rect x="${effX0.toFixed(1)}" y="${padT}" width="${Math.max(2, effX1 - effX0).toFixed(1)}" height="${ph}" fill="#1E6B4E" fill-opacity="0.08" />
        <line x1="${snrX.toFixed(1)}" y1="${padT}" x2="${snrX.toFixed(1)}" y2="${padT + ph}" stroke="#1E6B4E" stroke-dasharray="3,3" stroke-width="1" opacity="0.65"/>
        <!-- Axes -->
        <line x1="${padL}" y1="${padT + ph}" x2="${padL + pw}" y2="${padT + ph}" stroke="#9AA9A0" stroke-width="1"/>
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + ph}" stroke="#9AA9A0" stroke-width="1"/>
        <!-- Effective Curve -->
        <polyline fill="none" stroke="#1E6B4E" stroke-width="1.9" points="${polyPts}" />
        ${quarantinedMarks}
        ${curatedMarks}
        <!-- Labels -->
        <text x="${padL}" y="${H - 10}" font-size="10.5" fill="#5D6E64">${xMin.toPrecision(3)} ${escapeHtml(xm.canonical_si_unit)}</text>
        <text x="${effX1.toFixed(1)}" y="${H - 10}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1E6B4E">有效上限 ${ew.x_effective_physical_range[1]} ${escapeHtml(xm.canonical_si_unit)}</text>
        <text x="${padL + pw}" y="${H - 10}" text-anchor="end" font-size="10.5" fill="#8A9890">${xMax.toPrecision(3)}</text>
        <text x="${padL - 6}" y="${padT + 9}" text-anchor="end" font-size="10" fill="#5D6E64">${effMaxY.toExponential(2)}</text>
        <text x="${padL - 6}" y="${padT + ph}" text-anchor="end" font-size="10" fill="#5D6E64">0</text>
      </svg>
    </div>
  `;
}

/* ============================================================================
   1-Click Zero-Token Physics & Lean 4 Playgrounds
   ============================================================================ */
async function runP0Demo(customFile = null) {
  if (state.busy) return;
  state.busy = true;
  const fObj = customFile || state.attachedFile || {
    filename: "messy_ppms_lockin.dat",
    content: state.samples.chaotic_ppms_dat,
  };
  appendUserMessage(`整理实验数据：${fObj.filename}（提取 H → O 有效物理区间并生成预整编方案）`);
  const turn = createAssistantTurn("Stage 0.0 零 Token 实验预整编器 (TCB)");
  upsertStagePill(turn, "P0", "running", `正在解析 ${fObj.filename} 并剥离仪器过载/削顶伪饱和…`);

  try {
    const resp = await fetch("/api/curate-data", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(fObj),
    });
    const res = await resp.json();
    if (!res.ok) throw new Error(res.error || "预整编失败");
    const rep = res.report;
    const ew = rep.effective_physical_window;
    const inv = rep.preliminary_invariants_diagnosis;

    upsertStagePill(
      turn,
      "P0",
      "completed",
      `0-Token 预整编完成 · 有效物理窗口 [${ew.x_effective_physical_range[0]}, ${ew.x_effective_physical_range[1]}] ${rep.selected_roles.independent_control_x.canonical_si_unit}`
    );
    registerAndAppendArtifactCard(turn, {
      id: `p0_${res.run_id}`,
      kind: "p0_curation",
      title: `00-实验数据预整编方案 (${fObj.filename})`,
      badge: "0-Token · H/O Window",
      markdown: rep.markdown_plan,
      report: rep,
      raw_scatter: res.raw_scatter,
    });
    turn.proseBox.innerHTML = renderSimpleMarkdown(
      `已完成 **Stage 0.0 只读预整编**（消耗 \`0\` LLM Token）：\n` +
      `- **SI 归一化**：\`${rep.selected_roles.independent_control_x.raw_header}\` → \`${rep.selected_roles.independent_control_x.canonical_si_unit}\`，\`${rep.selected_roles.observable_y.raw_header}\` → \`${rep.selected_roles.observable_y.canonical_si_unit}\`\n` +
      `- **H → O 有效建模区间**：**\`[${ew.x_effective_physical_range[0]}, ${ew.x_effective_physical_range[1]}]\`**（自动剥离高端 ADC 硬削顶点 \`${ew.rail_clipped_points_removed}\` 个，总计隔离异常/漂移/过载 \`${rep.row_accounting.discarded_or_quarantined_rows}\` 行并全量记入台账）\n` +
      `- **几何不变量预拟合**：单调性 \`${inv.first_derivative_sign}\` · 二阶特征 \`${inv.second_derivative_regime}\` · 起始幂指数 **\`${inv.onset_power_exponent_estimate}\`** (95% CI \`${JSON.stringify(inv.onset_power_exponent_95ci)}\`)`
    );
    await bootstrap();
  } catch (err) {
    upsertStagePill(turn, "P0", "error", err.message);
  } finally {
    state.busy = false;
  }
}

async function runCrucialExperimentDemo(customPair = null, customLabel = null) {
  if (state.busy) return;
  state.busy = true;
  const pairPayload = customPair || state.samples.crucial_experiment;
  const xSym = pairPayload.independent_var || "B";
  const ySym = pairPayload.observable_var || "V";
  appendUserMessage(
    customLabel
      ? `⚖️ 判决实验分离定理（${customLabel}）：编译并证明 ${pairPayload.proposal_a.proposal_id} 与 ${pairPayload.proposal_b.proposal_id} 在全正参数锥上的无参数不相交定理`
      : "判决实验：编译并证明单通道 Langmuir 饱和 (M1) 与双体协同 Hill-2 饱和 (M2) 的 Lean 4 全参数锥分离定理"
  );
  const turn = createAssistantTurn("v2.6.0 判决性实验编译器 (0-Token + Lean 4 Kernel)");
  upsertStagePill(turn, "CE", "running", "正在搜索消除自由尺度参数的交叉探针 λ* 并调用 lake env lean 核验…");

  try {
    const resp = await fetch("/api/crucial-experiment", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(pairPayload),
    });
    const res = await resp.json();
    const rep = res.report || {};
    if (!res.ok) throw new Error(rep.reason || res.error || "分离定理编译未通过");

    upsertStagePill(
      turn,
      "CE",
      "completed",
      `Lean 4 内核验证通过 (crucial_experiment_disjoint · λ* = ${rep.probe_multiplier_lambda})`
    );
    registerAndAppendArtifactCard(turn, {
      id: `ce_${Date.now()}`,
      kind: "lean_proof",
      title: `CrucialExperiment.lean (${rep.mechanism_a_id} vs ${rep.mechanism_b_id})`,
      badge: rep.lean_kernel_verified ? "Lean 4 + 中/EN 讲义" : "Compiled",
      code: res.lean_code,
      lecture: res.lecture,
      defaultToLecture: true,
      bannerHtml: `<div class="verify-banner ok">✓ <strong>lake env lean + #print axioms 核验通过</strong> · 探测点 ${escapeHtml(xSym)}* = ${rep.probe_multiplier_lambda} · ${escapeHtml(xSym)}₁/₂ · 无量纲分离间隙 ΔR = ${rep.separation_gap}</div>`,
    });
    turn.proseBox.innerHTML = renderSimpleMarkdown(
      `已在 **\`0\` LLM Token** 下完成竞争机制判决性实验设计与 Lean 4 严格证明：\n` +
      `- **标定方式**：先在任意未知正参数下测出半饱和点 $${xSym}_{1/2}$（使 $${ySym}(${xSym}_{1/2}) = \\frac{1}{2} ${ySym}_{\\max}$），再在 **$${xSym}^* = ${rep.probe_multiplier_lambda}\\, ${xSym}_{1/2}$** 处测量归一化比值 $R = ${ySym}(${xSym}^*)/${ySym}_{\\max}$\n` +
      `- **无参数预测分离**：\`${rep.mechanism_a_id}\` 恒预测 $R_A = ${rep.prediction_a_exact}$（\`${rep.prediction_a_float}\`），而 \`${rep.mechanism_b_id}\` 恒预测 $R_B = ${rep.prediction_b_exact}$（\`${rep.prediction_b_float}\`，决策阈值 \`${rep.decision_threshold_rational}\`，分离间隙 $\\Delta R = ${rep.separation_gap}$）\n` +
      `- **所需实验精度**：$2\\sigma$ 区分仅需相对误差 $\\le ${(rep.required_relative_precision_2sigma * 100).toFixed(2)}\\%$；$5\\sigma$ 判决需 $\\le ${(rep.required_relative_precision_5sigma * 100).toFixed(2)}\\%$ · 内核公理 \`${JSON.stringify(rep.lean_axioms)}\``
    );
    await bootstrap();
  } catch (err) {
    upsertStagePill(turn, "CE", "error", err.message);
  } finally {
    state.busy = false;
  }
}

async function runQuickLeanDemo(customCode = null, customTitle = "QuickPhysicsVerification.lean") {
  if (state.busy) return;
  state.busy = true;
  const code = customCode || state.samples.lean_snippet;
  appendUserMessage(`调用本地 Lean 4 + Mathlib4 内核审计物理定理 (${customTitle})`);
  const turn = createAssistantTurn("Stage 2 Lean 4 内核门禁 (#print axioms)");
  upsertStagePill(turn, "LV", "running", "正在运行 14 规则反作弊词法扫描与 lake env lean 编译审计…");

  try {
    const resp = await fetch("/api/verify-lean", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    const res = await resp.json();
    upsertStagePill(
      turn,
      "LV",
      res.ok ? "completed" : "error",
      res.ok ? `PASSED_VERIFIED · ${res.theorem_audited || customTitle}` : "Lean 4 编译未通过"
    );
    const bannerHtml = res.ok
      ? `<div class="verify-banner ok">✓ <strong>PASSED_VERIFIED</strong> · <code>${escapeHtml(res.compiler_output)}</code></div>`
      : `<div class="verify-banner err">✕ <strong>编译诊断</strong><br/><code>${escapeHtml(res.compiler_output)}</code></div>`;
    registerAndAppendArtifactCard(turn, {
      id: `lv_${Date.now()}`,
      kind: "lean_proof",
      title: customTitle,
      badge: res.ok ? "PASSED · 中/EN 讲义" : "ERROR",
      code,
      lecture: res.lecture,
      bannerHtml,
    });
    turn.proseBox.innerHTML = renderSimpleMarkdown(
      res.ok
        ? `定理 \`${res.theorem_audited || customTitle}\` 已通过 **Lean 4 内核类型检查与公理闭包审计**：\n\`\`\`text\n${res.compiler_output}\n\`\`\``
        : `内核返回以下错误诊断：\n\`\`\`text\n${res.compiler_output}\n\`\`\``
    );
    await bootstrap();
  } catch (err) {
    upsertStagePill(turn, "LV", "error", err.message);
  } finally {
    state.busy = false;
  }
}

async function runBilingualLectureDemo() {
  if (state.busy) return;
  state.busy = true;
  appendUserMessage("生成零跳步中英双语可展开演算讲义：反编译双体协同磁输运主方程推导与 Astra Lean 4 黑箱战术 (field_simp / div_lt_iff₀ / nlinarith)");
  const turn = createAssistantTurn("零跳步中英双语教学反编译器 (SymPy + Lean 4 AST)");
  upsertStagePill(turn, "LEC", "running", "正在用 SymPy 逐项验算量纲/级数/拐点并反编译 Lean 4 战术黑箱…");

  try {
    const resp = await fetch("/api/derivation-guide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        proposal: state.samples.crucial_experiment.proposal_b,
        lean_code: state.samples.lean_snippet,
        title: "Two-Body Cooperative Saturation & Lean 4 Proof",
      }),
    });
    const res = await resp.json();
    if (!res.ok) throw new Error(res.error || "反编译讲义失败");
    const lec = res.lecture;
    const totalSteps = (lec.theorems || []).reduce((acc, t) => acc + (t.backbone_steps || []).length, 0);

    upsertStagePill(turn, "LEC", "completed", `零跳步中英双语讲义已生成 · ${lec.theorems.length} 大章节 / ${totalSteps} 步透明演算`);
    registerAndAppendArtifactCard(turn, {
      id: `lec_${Date.now()}`,
      kind: "bilingual_lecture",
      title: "01-中英双语可展开演算讲义 (Bilingual Derivation Lecture)",
      badge: "中 / EN · 零跳步",
      code: state.samples.lean_snippet,
      lecture: lec,
      defaultToLecture: true,
    });
    turn.proseBox.innerHTML = renderSimpleMarkdown(
      `已将主控物理方程与 Lean 4 形式化证明反编译为 **中英双语三层可展开演算讲义**（消耗 \`0\` LLM Token）：\n` +
      `- **语言一键切换**：右侧面板顶部支持 **\`中英对照 (Bilingual)\`**、**\`仅中文\`**、**\`English\`** 实时切换，按 \`⌘S\` 可直接导出对应语言 Markdown 讲义。\n` +
      `- **三层渐进展开**：每一步均明确列出 **① 数学变换与合法性护栏（Rule & Guard）**、**② 物理与几何直觉（Physical Intuition）**、**③ 可折叠草稿纸代数细节（如精确协同拐点 $B_{\\mathrm{infl}} = \\frac{\\sqrt{3}}{3} B_{1/2}$ 与 \`nlinarith\` 逐项对消）**，并支持点击任意单步 **\`💬 追问此步 · 数值验算\`**。`
    );
    await bootstrap();
  } catch (err) {
    upsertStagePill(turn, "LEC", "error", err.message);
  } finally {
    state.busy = false;
  }
}

async function openCommittedTheory(name) {
  const resp = await fetch(`/api/theory?name=${encodeURIComponent(name)}`);
  const res = await resp.json();
  if (!res.ok) return;
  const artId = `theory_${name}`;
  state.artifacts[artId] = {
    id: artId,
    kind: "lean_proof",
    title: `SciDiscovery.Theories.${name}`,
    badge: "SciDiscovery · 中/EN 讲义",
    code: res.code,
    lecture: res.lecture,
    defaultToLecture: true,
    bannerHtml: `<div class="verify-banner ok">✓ 持久化回归理论库模块 · 路径 <code>${escapeHtml(res.path)}</code></div>`,
  };
  openArtifactInDrawer(artId, "lecture");
}

function openRSIInspector() {
  if (!state.engine) return;
  const rsi = state.engine.rsi;
  const c3Rows = (rsi.c3_rules || [])
    .map(
      (r) =>
        `<li><code>${escapeHtml(r.rule_id)}</code> — 触发 <code>${escapeHtml(r.trigger_pattern)}</code> · 命中胜率 <strong>${r.passes_after_retrieval}/${r.retrievals}</strong><br/><span style="color:var(--text-secondary)">${escapeHtml(r.fix_guidance)}</span></li>`
    )
    .join("");
  const c6Rows = (rsi.c6_skills || [])
    .map(
      (s) =>
        `<li><code>${escapeHtml(s.skill_id)}</code> — AST 按需触发 <code>${escapeHtml((s.ast_triggers || []).join(", "))}</code> · 胜率 <strong>${s.passes_after_retrieval}/${s.retrievals}</strong></li>`
    )
    .join("");

  const artId = "rsi_inspector";
  state.artifacts[artId] = {
    id: artId,
    kind: "rsi_inspector",
    title: "Harness² 自进化记忆树与 SHA-256 TCB 铁壁",
    badge: `${state.engine.tcb_files_locked}/${state.engine.tcb_files_locked} TCB Verified`,
    html: `
      <div class="verify-banner ok">✓ <strong>Immutable TCB SHA-256 完整性校验通过</strong>（${state.engine.tcb_files_locked} 个核心门禁/寻题罗盘/预整编器/物理引擎/Schema 文件只读锁死，防止自进化篡改裁判）</div>
      <div class="msg-prose">
        <h3>内存字节配额使用率 (零闲置膨胀)</h3>
        <ul>
          <li><code>c3</code> 常驻 Mathlib 排错记忆：<strong>${rsi.byte_usage.c3_bytes} / 2048 B</strong></li>
          <li><code>c5</code> Stage 0 量纲态射记忆：<strong>${rsi.byte_usage.c5_bytes} / 2048 B</strong></li>
          <li><code>c6</code> AST 按需证明蓝图最大单文件：<strong>${rsi.byte_usage.max_c6_skill_bytes} / 1536 B</strong>（闲时消耗 0 Token）</li>
          <li><code>SciDiscovery</code> 已索引跨课题可复用引理：<strong>${rsi.reusable_lemmas_count} 条</strong></li>
        </ul>
        <h3>c3 活跃排错规则 (低胜率自动隔离)</h3>
        <ul>${c3Rows}</ul>
        <h3>c6 AST 触发式证明蓝图</h3>
        <ul>${c6Rows}</ul>
      </div>
    `,
  };
  openArtifactInDrawer(artId);
}

/* ============================================================================
   Stage -1 Research Problem Compass (Experimental Physics & Life Sciences)
   ============================================================================ */
function renderCompassParetoSVG(portfolio) {
  const gc = portfolio.grand_challenge || null;
  const flags = portfolio.flagship_recommendations || [];
  const qwins = portfolio.tactical_quick_wins || [];

  const W = 540, H = 205, padL = 48, padR = 22, padT = 22, padB = 34;
  const pw = W - padL - padR;
  const ph = H - padT - padB;
  const sx = (tr) => padL + ((Math.max(30, Math.min(100, Number(tr) || 75)) - 30) / 70) * pw;
  const sy = (im) => padT + ph - ((Math.max(60, Math.min(100, Number(im) || 85)) - 60) / 40) * ph;

  const sweetX = sx(75);
  const sweetY = sy(100);
  const sweetH = sy(82) - sweetY;

  let ptsHtml = "";
  if (gc) {
    const cx = sx(gc.tractability_score || 54).toFixed(1);
    const cy = sy(gc.importance_score || 96).toFixed(1);
    ptsHtml += `
      <g>
        <circle cx="${cx}" cy="${cy}" r="6" fill="#B57B2E" fill-opacity="0.2" stroke="#B57B2E" stroke-width="1.6"/>
        <circle cx="${cx}" cy="${cy}" r="2.8" fill="#B57B2E"/>
        <text x="${Number(cx) + 9}" y="${Number(cy) + 4}" font-size="10.5" font-weight="600" fill="#8D5D1C">🏔️ 圣杯题 (需降维阶梯)</text>
      </g>`;
  }
  flags.forEach((c, idx) => {
    const aud = c.tcb_audit || {};
    const cx = sx(aud.adjusted_tractability_score || c.tractability_score || 88).toFixed(1);
    const cy = sy(aud.importance_score || c.importance_score || 92).toFixed(1);
    const labelOffY = idx % 2 === 0 ? 4 : 15;
    ptsHtml += `
      <g>
        <circle cx="${cx}" cy="${cy}" r="7.5" fill="#1E6B4E" fill-opacity="0.18"/>
        <circle cx="${cx}" cy="${cy}" r="4.2" fill="#1E6B4E" stroke="#FFFFFF" stroke-width="1.2"/>
        <text x="${Number(cx) - 9}" y="${Number(cy) + labelOffY}" text-anchor="end" font-size="10.4" font-weight="650" fill="#16523B">🎯 ${escapeHtml((c.topic_id || `Q${idx + 1}`).slice(0, 14))}</text>
      </g>`;
  });
  qwins.forEach((c, idx) => {
    const aud = c.tcb_audit || {};
    const cx = sx(aud.adjusted_tractability_score || c.tractability_score || 94).toFixed(1);
    const cy = sy(aud.importance_score || c.importance_score || 83).toFixed(1);
    ptsHtml += `
      <g>
        <circle cx="${cx}" cy="${cy}" r="4" fill="#3C8D6D" stroke="#FFFFFF" stroke-width="1.1"/>
        <text x="${Number(cx) - 8}" y="${Number(cy) + 12}" text-anchor="end" font-size="10.1" fill="#2A6B52">⚡ ${escapeHtml((c.topic_id || `QW${idx + 1}`).slice(0, 14))}</text>
      </g>`;
  });

  return `
    <div class="ho-chart-card" style="margin-bottom:13px;">
      <div class="ho-chart-header">
        <span>二维选题帕累托前沿：领域理论重要性 × (3σ 实验信噪比 + 形式化可切入度)</span>
        <div class="ho-legend">
          <span><strong style="color:#1E6B4E;">●</strong> 旗舰甜点区</span>
          <span><strong style="color:#B57B2E;">●</strong> 远期圣杯</span>
        </div>
      </div>
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="auto" style="display:block;">
        <rect x="${sweetX.toFixed(1)}" y="${sweetY.toFixed(1)}" width="${(padL + pw - sweetX).toFixed(1)}" height="${Math.max(12, sweetH).toFixed(1)}" rx="6" fill="#1E6B4E" fill-opacity="0.08" stroke="#1E6B4E" stroke-dasharray="3,3" stroke-opacity="0.4"/>
        <text x="${(padL + pw - 7).toFixed(1)}" y="${(sweetY + 13).toFixed(1)}" text-anchor="end" font-size="9.8" font-weight="600" fill="#1E6B4E" opacity="0.82">立项甜点区</text>
        <line x1="${padL}" y1="${padT + ph}" x2="${padL + pw}" y2="${padT + ph}" stroke="#9AA9A0" stroke-width="1"/>
        <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT + ph}" stroke="#9AA9A0" stroke-width="1"/>
        ${ptsHtml}
        <text x="${padL}" y="${H - 9}" font-size="10" fill="#6D7E74">30 (高实验/数学门槛)</text>
        <text x="${padL + pw / 2}" y="${H - 9}" text-anchor="middle" font-size="10.3" font-weight="600" fill="#46584E">实验可操作性与形式化可攻克度 →</text>
        <text x="${padL + pw}" y="${H - 9}" text-anchor="end" font-size="10" fill="#1E6B4E">100</text>
        <text x="${padL - 6}" y="${padT + 9}" text-anchor="end" font-size="10" fill="#5D6E64">100</text>
        <text x="${padL - 6}" y="${padT + ph / 2}" text-anchor="end" font-size="9.8" fill="#5D6E64">重要度</text>
        <text x="${padL - 6}" y="${padT + ph}" text-anchor="end" font-size="10" fill="#5D6E64">60</text>
      </svg>
    </div>
  `;
}

function renderProblemCompassDrawerHTML(art) {
  const port = art.portfolio || {};
  const summ = port.portfolio_audit_summary || {};
  const gc = port.grand_challenge || null;
  const flags = port.flagship_recommendations || [];
  const qwins = port.tactical_quick_wins || [];
  const land = port.evidence_landscape || {};
  const isBio = port.domain === "life_sciences" || port.domain === "biophysics_cross";

  const demoSwitcher = `
    <div class="compass-header-strip">
      <div class="seg-group">
        <button type="button" class="seg-btn ${isBio ? "active" : ""}" data-compass-demo="life_sciences_llps_noise">🧬 生命科学样板 (LLPS 凝聚体噪声)</button>
        <button type="button" class="seg-btn ${!isBio ? "active" : ""}" data-compass-demo="experimental_physics_kagome_hall">⚛️ 实验物理样板 (笼目反常霍尔)</button>
      </div>
      <span class="nav-tag">${escapeHtml(port.domain_label_zh || port.domain || "双栖寻题罗盘")}</span>
    </div>
  `;

  const bannerHtml = `
    <div class="verify-banner ok" style="margin-bottom:11px;">
      ✓ <strong>0-Token 领域可行性审计通过</strong> · 满足 3σ 信噪比与实验室约束：<strong>${summ.snr_and_lab_feasible_topics || 0}/${summ.total_actionable_topics || 0} 项</strong>
      · 实验室条件：<code>${escapeHtml(port.lab_constraints || summ.lab_constraints_applied || "常规配置")}</code>
    </div>
  `;

  const tensionHtml = port.field_tension_overview_zh
    ? `<div class="compass-tension-box"><strong>⚡ 领域核心矛盾诊断：</strong>${inlineFormat(port.field_tension_overview_zh)}</div>`
    : "";

  let gcHtml = "";
  if (gc) {
    const ladderRows = (gc.decomposed_ladder || [])
      .map(
        (st) => `<div class="compass-ladder-step"><strong>${escapeHtml(st.step || "")}</strong>：${inlineFormat(st.focus_zh || "")}</div>`
      )
      .join("");
    gcHtml = `
      <div class="compass-holy-card">
        <div class="compass-card-top">
          <span class="compass-archetype-pill" style="background:#FDF5E8;border-color:#E7CFA8;color:#8D5D1C;">🏔️ 领域远期圣杯问题 · Grand Challenge</span>
          <div class="compass-metrics-row">
            <span class="compass-score-chip">重要性 ${gc.importance_score || 96}</span>
            <span class="compass-score-chip">直接强攻度 ${gc.tractability_score || 54}</span>
          </div>
        </div>
        <div class="compass-topic-title">${inlineFormat(gc.title_zh || "")}</div>
        <div class="compass-topic-title-en">${escapeHtml(gc.title_en || "")}</div>
        <div style="font-size:12.4px;color:var(--text-secondary);line-height:1.55;">${inlineFormat(gc.why_holy_grail_zh || "")}</div>
        ${ladderRows ? `<div class="compass-ladder-list">${ladderRows}</div>` : ""}
      </div>
    `;
  }

  const renderCardList = (cards, tierBadgePrefix) =>
    cards
      .map((c) => {
        const aud = c.tcb_audit || {};
        const snr = aud.snr_budget || {};
        const rat = aud.ratiometric_audit || {};
        const expD = c.experimental_design || {};
        const rt = c.red_team_critique || {};
        const anchors = c.evidence_anchors || [];
        const scoop = c.scoop_check || {};
        const hasCrucial = Boolean(c.crucial_pair_seed);

        const ratChip = rat.checked && rat.gain_scale_invariant
          ? `<span class="compass-score-chip compass-snr-ok" title="SymPy 符号证明 dR/d(alpha_gain) == 0，彻底消除荧光漂白与批次增益伪影">✓ 比率增益不变</span>`
          : "";
        const snrChip = snr.snr_feasible
          ? `<span class="compass-score-chip compass-snr-ok">✓ 3σ 判决需 N≥${snr.required_replicates_for_3sigma} 重复 (ΔR=${snr.expected_dimensionless_separation_delta_r})</span>`
          : `<span class="compass-score-chip compass-snr-warn">⚠ 需 N≥${snr.required_replicates_for_3sigma || "?"} 重复</span>`;

        const anchorRows = anchors
          .map((a) => {
            const ident = String(a.identifier || "");
            const href = ident.startsWith("10.")
              ? `https://doi.org/${ident}`
              : ident.startsWith("http")
              ? ident
              : "";
            const linkHtml = href
              ? `<a href="${escapeHtml(href)}" target="_blank" rel="noopener" style="color:var(--accent);text-decoration:underline;">${escapeHtml(ident)}</a>`
              : `<code>${escapeHtml(ident)}</code>`;
            return `<li style="margin-bottom:4px;">${escapeHtml(a.citation || "")} (${linkHtml} · <code>${escapeHtml(a.provenance_status || "ANCHOR")}</code>)</li>`;
          })
          .join("");

        const scoopLine = scoop.checked_live
          ? `<div style="margin-top:5px;font-size:11.6px;color:var(--text-secondary);">🔍 实时撞车查重 (<code>${escapeHtml(scoop.query_used || "")}</code>)：风险等级 <strong>${escapeHtml(scoop.scoop_risk)}</strong></div>`
          : "";

        return `
          <div class="compass-topic-card" data-topic-card="${escapeHtml(c.topic_id)}">
            <div class="compass-card-top">
              <span class="compass-archetype-pill">${tierBadgePrefix} · ${escapeHtml(aud.archetype_label_zh || c.archetype || "前沿断层")}</span>
              <div class="compass-metrics-row">
                <span class="compass-score-chip">重要性 ${aud.importance_score || c.importance_score}</span>
                <span class="compass-score-chip">可切入度 ${aud.adjusted_tractability_score || c.tractability_score}</span>
                ${ratChip}
                ${snrChip}
              </div>
            </div>
            <div class="compass-topic-title">${inlineFormat(c.title_zh || "")}</div>
            <div class="compass-topic-title-en">${escapeHtml(c.title_en || "")}</div>
            <div style="font-size:12.4px;color:var(--text-secondary);line-height:1.55;"><strong>矛盾断层：</strong>${inlineFormat(c.core_tension_zh || "")}</div>
            <div class="compass-sharp-q"><strong>🎯 精确科学追问：</strong>${inlineFormat(c.sharp_question_zh || "")}</div>

            <div class="compass-exp-grid">
              <div class="compass-exp-cell">
                <span class="compass-exp-label">🎛 主调谐自变量旋钮</span>
                ${inlineFormat(expD.control_knob_x || "")}
              </div>
              <div class="compass-exp-cell">
                <span class="compass-exp-label">🔀 打破机制简并的正交扰动</span>
                ${inlineFormat(expD.orthogonal_perturbation || "")}
              </div>
              <div class="compass-exp-cell">
                <span class="compass-exp-label">📏 标度不变读出可观测量</span>
                ${inlineFormat(expD.readout_observable || "")}
              </div>
              <div class="compass-exp-cell">
                <span class="compass-exp-label">📊 实验误差与分离度预算</span>
                单次相对误差 <code>σ ≈ ${((snr.typical_measurement_rel_error || 0.05) * 100).toFixed(1)}%</code> · 无量纲分离 <code>ΔR = ${snr.expected_dimensionless_separation_delta_r}</code>
              </div>
            </div>

            <details class="step-subdrawer">
              <summary>🩸 展开红队审稿人（PRL / Cell Systems 视角）致命挑刺与实验封堵方案</summary>
              <div class="substep-item"><strong>审稿人拒稿质疑：</strong>${inlineFormat(rt.fatal_flaw_challenge_zh || "")}</div>
              <div class="substep-item"><strong>对照与分析防守：</strong>${inlineFormat(rt.defense_protocol_zh || "")}</div>
            </details>

            ${
              anchorRows || scoopLine
                ? `<details class="step-subdrawer">
                     <summary>📚 展开证据链文献锚点 (${anchors.length} 篇) 与防撞车查重记录</summary>
                     <div class="substep-item">
                       <ul style="margin:0;padding-left:18px;font-size:12px;">${anchorRows}</ul>
                       ${scoopLine}
                     </div>
                   </details>`
                : ""
            }

            <div class="compass-actions-bar">
              <button type="button" class="compass-promote-btn" data-promote-topic="${escapeHtml(c.topic_id)}">
                🚀 脱敏立项 (.vault 封存引文) · 推导主方程与 Lean 4 证明
              </button>
              ${
                hasCrucial
                  ? `<button type="button" class="compass-crucial-btn" data-crucial-topic="${escapeHtml(c.topic_id)}">
                       ⚖️ 编译两派机制 Lean 4 判决分离定理
                     </button>`
                  : ""
              }
            </div>
            <div class="compass-receipt-slot"></div>
          </div>
        `;
      })
      .join("");

  const livePoolNote =
    (land.papers || []).length > 0
      ? `<details class="step-subdrawer" style="margin-top:8px;">
           <summary>🌐 本次探索检索到的实时学术库证据池 (${land.papers.length} 篇 · ${escapeHtml((land.sources_queried || []).join(" / "))})</summary>
           <div class="substep-item">
             <ul style="margin:0;padding-left:18px;font-size:11.9px;line-height:1.55;">
               ${(land.papers || [])
                 .map(
                   (p) =>
                     `<li>[${escapeHtml(p.source_db)}] <strong>${escapeHtml(p.title)}</strong> — ${escapeHtml(p.authors)} (${p.year}) ${
                       p.url ? `<a href="${escapeHtml(p.url)}" target="_blank" rel="noopener" style="color:var(--accent);">链接 ↗</a>` : ""
                     }</li>`
                 )
                 .join("")}
             </ul>
           </div>
         </details>`
      : "";

  return `
    ${demoSwitcher}
    ${bannerHtml}
    ${renderCompassParetoSVG(port)}
    ${tensionHtml}
    ${gcHtml}
    ${renderCardList(flags, "🎯 旗舰主推")}
    ${renderCardList(qwins, "⚡ 快速突破")}
    ${livePoolNote}
  `;
}

function bindProblemCompassDrawerEvents(container, art) {
  const port = art.portfolio || {};
  const allCards = [...(port.flagship_recommendations || []), ...(port.tactical_quick_wins || [])];

  container.querySelectorAll("[data-compass-demo]").forEach((btn) => {
    btn.addEventListener("click", () => {
      runProblemCompassDemo(btn.dataset.compassDemo);
    });
  });

  container.querySelectorAll("[data-promote-topic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (state.busy) return;
      const tid = btn.dataset.promoteTopic;
      const card = allCards.find((c) => c.topic_id === tid) || allCards[0];
      if (!card) return;
      const slot = btn.closest(".compass-topic-card").querySelector(".compass-receipt-slot");
      btn.disabled = true;
      slot.innerHTML = `<div class="compass-vault-receipt">🔒 正在将竞争文献与作者信息加密封存至 .vault/ 并生成双盲立项契约…</div>`;
      try {
        const resp = await fetch("/api/compass-promote", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ portfolio: port, topic_id: tid }),
        });
        const res = await resp.json();
        if (!res.ok) throw new Error(res.error || "脱敏立项失败");
        const ho = res.handoff;
        slot.innerHTML = `<div class="compass-vault-receipt">✓ 引文已封存 .vault/ (sha256:${escapeHtml(ho.vault_sha256.slice(0, 14))}) · 已启动双盲主方程锁定与 Lean 4 证明</div>`;
        await sendPrompt({
          mode: "pipeline",
          prompt: ho.blinded_synthesis_prompt,
          seed_proposal: card.mvp_formal_seed || null,
          display_text: `🚀 [Compass 脱敏立项 ${tid}] ${card.title_zh}\n（竞争文献已封存 .vault/ sha256:${ho.vault_sha256.slice(0, 12)}，启动双盲 7D SI 本构锁定、Lean 4 证明与双语演算讲义）`,
        });
      } catch (err) {
        slot.innerHTML = `<div class="verify-banner err">${escapeHtml(err.message)}</div>`;
      } finally {
        btn.disabled = false;
      }
    });
  });

  container.querySelectorAll("[data-crucial-topic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (state.busy) return;
      const tid = btn.dataset.crucialTopic;
      const card = allCards.find((c) => c.topic_id === tid);
      if (!card || !card.crucial_pair_seed) return;
      await runCrucialExperimentDemo(card.crucial_pair_seed, card.title_zh);
    });
  });
}

async function runProblemCompassDemo(demoKey = "life_sciences_llps_noise") {
  if (state.busy) return;
  state.busy = true;
  const isBio = demoKey === "life_sciences_llps_noise";
  appendUserMessage(
    isBio
      ? "探索课题（生命科学）：细胞内液-液相分离（LLPS）凝聚体对信号转导与基因表达噪声是缓冲还是超敏放大？｜实验室手段：活细胞双色荧光成像 + CRISPRi + 流式细胞术（不做冷冻电镜）"
      : "探索课题（实验物理）：二维笼目金属 AV3Sb5 低场巨反常霍尔拐点（手性磁通环流相 vs 顺磁杂质斜散射）判决课题｜实验室手段：PPMS 低温强磁输运 + 锁相放大器（无极低温 STM）"
  );
  const turn = createAssistantTurn("Stage -1 课题探索与寻题罗盘 (物理 & 生命科学双栖 TCB)");
  upsertStagePill(turn, "C_DEMO", "running", "正在执行 4 类断层算子推演、SymPy 比率增益抵消与 3σ 重复数预算审计…");

  try {
    const resp = await fetch("/api/compass-demo", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ demo_key: demoKey }),
    });
    const res = await resp.json();
    if (!res.ok) throw new Error(res.error || "课题罗盘加载失败");
    const port = res.portfolio;
    const summ = port.portfolio_audit_summary || {};
    const gc = port.grand_challenge || {};

    upsertStagePill(
      turn,
      "C_DEMO",
      "completed",
      `0-Token 审计完成 · ${port.domain_label_zh} · ${summ.snr_and_lab_feasible_topics}/${summ.total_actionable_topics} 项满足 3σ 信噪比预算`
    );
    registerAndAppendArtifactCard(turn, {
      id: `compass_demo_${demoKey}_${Date.now()}`,
      kind: "problem_compass",
      title: `00-课题探索与重要问题罗盘 (${isBio ? "生命科学 · LLPS 噪声消歧" : "实验物理 · 笼目反常霍尔"})`,
      badge: `${isBio ? "生命科学" : "实验物理"} · ${summ.snr_and_lab_feasible_topics} 项可立项`,
      portfolio: port,
      markdown: port.markdown_report,
    });

    const flagBullets = (port.flagship_recommendations || [])
      .map(
        (c) =>
          `- **🎯 旗舰推荐 \`${c.topic_id}\`**：**${c.title_zh}**（\`${(c.tcb_audit || {}).archetype_label_zh}\` · $3\\sigma$ 判决需独立重复 $N \\ge ${((c.tcb_audit || {}).snr_budget || {}).required_replicates_for_3sigma}$）`
      )
      .join("\n");
    turn.proseBox.innerHTML = renderSimpleMarkdown(
      `已在 **\`0\` LLM Token** 下生成 **${port.domain_label_zh}** 课题探索看板（右侧面板可一键切换 **🧬 生命科学 / ⚛️ 实验物理** 双样板，或在底部输入框探索任意自定义大方向）：\n` +
        `- **🏔️ 领域圣杯与三阶降维阶梯**：**${gc.title_zh || ""}**\n` +
        `${flagBullets}\n` +
        `- **下一步闭环**：在右侧任一课题卡片点击 **\`🚀 脱敏立项 (.vault 封存引文)\`** 可一键启动双盲 7D SI 锁定、Lean 4 证明与中英双语演算讲义；或点击 **\`⚖️ 编译两派机制 Lean 4 判决分离定理\`** 直接证明无参数实验分离界。`
    );
    await bootstrap();
  } catch (err) {
    upsertStagePill(turn, "C_DEMO", "error", err.message);
  } finally {
    state.busy = false;
  }
}

/* ============================================================================
   Streaming Multi-Model Chat & Full Pipeline Runner (SSE)
   ============================================================================ */
async function sendPrompt(overridePayload = null) {
  if (overridePayload && typeof overridePayload.preventDefault === "function") {
    overridePayload = null;
  }
  if (state.busy) return;
  const input = $("#composer-input");
  const prompt = overridePayload ? overridePayload.prompt : input.value.trim();
  if (!prompt && !state.attachedFile && !overridePayload) return;

  const mode = overridePayload ? overridePayload.mode : $("#run-mode-select").value;
  const gear = (overridePayload && overridePayload.gear) || ($("#run-gear-select") ? $("#run-gear-select").value : "explore");
  const attached = overridePayload ? null : state.attachedFile ? { ...state.attachedFile } : null;
  const compassDomain = $("#compass-domain-select") ? $("#compass-domain-select").value : "auto";
  const labConstraints = $("#compass-lab-input") ? $("#compass-lab-input").value.trim() : "";

  state.busy = true;
  $("#btn-send").disabled = true;
  if (!overridePayload) {
    input.value = "";
    clearAttachment();
  }

  const userDisplay = overridePayload && overridePayload.display_text
    ? overridePayload.display_text
    : attached
    ? `[附件: ${attached.filename}]\n${prompt || "请整编该实验数据并分析有效物理区间"}`
    : mode === "compass" && labConstraints
    ? `🧭 [课题探索罗盘 | 实验室条件: ${labConstraints}]\n${prompt}`
    : prompt;
  appendUserMessage(userDisplay);

  const turn = createAssistantTurn("SciDiscovery 多模型协同引擎");

  try {
    let resp = null;
    const reqInit = {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "text/event-stream" },
      cache: "no-store",
      body: JSON.stringify({
        mode,
        gear,
        prompt,
        attached_file: attached,
        history: state.history,
        compass_domain: compassDomain,
        lab_constraints: labConstraints,
        seed_proposal: overridePayload ? overridePayload.seed_proposal : null,
      }),
    };
    try {
      resp = await fetch(`/api/stream-run?_t=${Date.now()}`, reqInit);
    } catch (firstErr) {
      const msg0 = String((firstErr && firstErr.message) || firstErr || "");
      if (/load failed|failed to fetch|networkerror/i.test(msg0)) {
        await new Promise((r) => setTimeout(r, 220));
        resp = await fetch(`/api/stream-run?_t=${Date.now()}&retry=1`, reqInit);
      } else {
        throw firstErr;
      }
    }

    if (!resp.ok || !resp.body) {
      throw new Error(`HTTP ${resp.status}: 本地引擎响应异常`);
    }

    const reader = resp.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";
    let streamFinished = false;

    while (!streamFinished) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const cutIdx = buffer.lastIndexOf("\n\n");
      if (cutIdx === -1) continue;
      const completeChunk = buffer.slice(0, cutIdx);
      buffer = buffer.slice(cutIdx + 2);
      const blocks = completeChunk.split("\n\n");

      for (const blk of blocks) {
        if (!blk.trim() || blk.trim().startsWith(":")) continue;
        let evName = "message";
        let dataStr = "";
        for (const ln of blk.split("\n")) {
          if (ln.startsWith("event:")) evName = ln.slice(6).trim();
          else if (ln.startsWith("data:")) dataStr += ln.slice(5).trim();
        }
        if (!dataStr) continue;
        const payload = JSON.parse(dataStr);
        handleSSEEvent(turn, evName, payload);
        if (evName === "done" || evName === "error_event") {
          streamFinished = true;
          break;
        }
      }
    }

    if (prompt) {
      state.history.push({ role: "user", content: prompt });
      if (turn.rawMarkdown) {
        state.history.push({ role: "assistant", content: turn.rawMarkdown });
      }
    }
    await bootstrap();
  } catch (err) {
    const rawMsg = String((err && err.message) || err || "未知异常");
    const friendly = /load failed|failed to fetch/i.test(rawMsg)
      ? "本地后台服务连接中断（可能正在热重启），请点击右上角「刷新版本」后重试"
      : rawMsg;
    upsertStagePill(turn, "ERR", "error", friendly);
  } finally {
    state.busy = false;
    $("#btn-send").disabled = false;
  }
}

function handleSSEEvent(turn, evName, data) {
  if (evName === "stage_update") {
    upsertStagePill(turn, data.stage, data.status, data.label);
  } else if (evName === "delta_reasoning") {
    turn.thinkingDetails.classList.remove("hidden");
    turn.thinkingPre.textContent += data.text || "";
    scrollBottom();
  } else if (evName === "delta_content") {
    turn.rawMarkdown += data.text || "";
    turn.proseBox.innerHTML = renderSimpleMarkdown(turn.rawMarkdown);
    scrollBottom();
  } else if (evName === "artifact_created") {
    registerAndAppendArtifactCard(turn, data);
  } else if (evName === "token_update" && data.ledger) {
    state.router.ledger = data.ledger;
    renderChrome();
  } else if (evName === "error_event") {
    upsertStagePill(turn, "ERR", "error", data.message || "执行出错");
    turn.proseBox.innerHTML += `<div class="verify-banner err">${escapeHtml(data.message)}</div>`;
  }
}

/* ============================================================================
   Token Router & Multi-Provider API Key Modal Logic
   ============================================================================ */
function openRouterModal(defaultTab = "tab-routing") {
  syncPendingFromRouter();
  renderRouterModal();
  switchModalTab(defaultTab);
  $("#router-modal-backdrop").classList.remove("hidden");
}

function switchModalTab(tabId) {
  $$(".modal-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabId));
  $$(".tab-pane").forEach((p) => p.classList.toggle("hidden", p.id !== tabId));
}

function renderRouterModal() {
  const rtr = state.router;
  const edits = state.pendingEdits;
  if (!rtr) return;

  // 1. Preset Buttons
  const pBtns = $("#preset-buttons");
  pBtns.innerHTML = "";
  Object.entries(rtr.routing_presets).forEach(([pid, pObj]) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `preset-btn ${edits.active_preset === pid ? "active" : ""}`;
    btn.textContent = pObj.label;
    btn.addEventListener("click", () => {
      edits.active_preset = pid;
      edits.role_routing = JSON.parse(JSON.stringify(pObj.roles));
      renderRouterModal();
    });
    pBtns.appendChild(btn);
  });

  // 2. 4-Role Routing Matrix
  const rGrid = $("#role-routing-grid");
  rGrid.innerHTML = "";
  (rtr.role_definitions || []).forEach((rdef) => {
    const rid = rdef.role_id;
    const cur = edits.role_routing[rid] || { provider: "gemini", model: "gemini-2.5-pro", reasoning_effort: "medium" };
    const provOpts = Object.values(edits.providers)
      .map((p) => `<option value="${escapeHtml(p.id)}" ${p.id === cur.provider ? "selected" : ""}>${escapeHtml(p.name)}${p.has_key ? " ✓" : ""}</option>`)
      .join("");
    const activeProv = edits.providers[cur.provider] || {};
    const listId = `dl_${rid}`;
    const modelDatalist = (activeProv.models || [])
      .map((m) => `<option value="${escapeHtml(m)}"></option>`)
      .join("");

    const row = document.createElement("div");
    row.className = "role-row-card";
    row.innerHTML = `
      <div>
        <div class="role-info-title">${escapeHtml(rdef.title)}</div>
        <div class="role-info-sub">${escapeHtml(rdef.subtitle)}</div>
      </div>
      <div>
        <select class="form-select role-prov-sel" data-role="${rid}">${provOpts}</select>
      </div>
      <div>
        <input class="form-input role-model-inp" data-role="${rid}" list="${listId}" value="${escapeHtml(cur.model || "")}" placeholder="输入或选择模型 ID" />
        <datalist id="${listId}">${modelDatalist}</datalist>
      </div>
      <div>
        <select class="form-select role-effort-sel" data-role="${rid}">
          <option value="low" ${cur.reasoning_effort === "low" ? "selected" : ""}>推理: Low</option>
          <option value="medium" ${cur.reasoning_effort === "medium" ? "selected" : ""}>推理: Medium</option>
          <option value="high" ${cur.reasoning_effort === "high" ? "selected" : ""}>推理: High</option>
        </select>
      </div>
    `;
    rGrid.appendChild(row);
  });

  rGrid.querySelectorAll(".role-prov-sel").forEach((sel) => {
    sel.addEventListener("change", (e) => {
      const rid = e.target.dataset.role;
      const newPid = e.target.value;
      edits.active_preset = "custom";
      edits.role_routing[rid].provider = newPid;
      edits.role_routing[rid].model = (edits.providers[newPid] || {}).default_model || "";
      renderRouterModal();
    });
  });
  rGrid.querySelectorAll(".role-model-inp").forEach((inp) => {
    inp.addEventListener("input", (e) => {
      edits.active_preset = "custom";
      edits.role_routing[e.target.dataset.role].model = e.target.value.trim();
    });
  });
  rGrid.querySelectorAll(".role-effort-sel").forEach((sel) => {
    sel.addEventListener("change", (e) => {
      edits.role_routing[e.target.dataset.role].reasoning_effort = e.target.value;
    });
  });

  // 3. Providers Master-Detail Editor
  if (!edits.providers[state.selectedProviderId]) {
    state.selectedProviderId = Object.keys(edits.providers)[0];
  }
  const pList = $("#provider-selector-list");
  pList.innerHTML = "";
  Object.values(edits.providers).forEach((p) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = `prov-list-btn ${p.id === state.selectedProviderId ? "active" : ""}`;
    b.innerHTML = `
      <span>${escapeHtml(p.name)}</span>
      <span style="font-size:11px;color:${p.has_key ? "var(--accent)" : "var(--text-muted)"};">${p.has_key ? "已就绪" : "待填 Key"}</span>
    `;
    b.addEventListener("click", () => {
      state.selectedProviderId = p.id;
      renderRouterModal();
    });
    pList.appendChild(b);
  });

  const curP = edits.providers[state.selectedProviderId];
  const pEd = $("#provider-editor-col");
  if (curP) {
    pEd.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h3 style="font-family:var(--font-serif);font-size:17px;">${escapeHtml(curP.name)}</h3>
        <span class="nav-tag">${curP.key_source ? `来源: ${escapeHtml(curP.key_source)}` : "未配置密钥"}</span>
      </div>
      <div style="display:grid;grid-template-columns:1.2fr 0.8fr;gap:10px;">
        <label class="field-group">
          <span>平台显示名称</span>
          <input id="pe-name" class="form-input" value="${escapeHtml(curP.name)}" />
        </label>
        <label class="field-group">
          <span>接口协议类型</span>
          <select id="pe-protocol" class="form-select">
            <option value="openai_compat" ${curP.protocol === "openai_compat" ? "selected" : ""}>OpenAI 兼容 (/chat/completions)</option>
            <option value="gemini_native" ${curP.protocol === "gemini_native" ? "selected" : ""}>Google Gemini 原生 REST (v1beta)</option>
            <option value="anthropic_native" ${curP.protocol === "anthropic_native" ? "selected" : ""}>Anthropic Claude 原生 (/messages)</option>
            <option value="dsh_astra_cli" ${curP.protocol === "dsh_astra_cli" ? "selected" : ""}>本机 DSH Astra 订阅无头桥接</option>
          </select>
        </label>
      </div>
      <label class="field-group">
        <span>API Base URL</span>
        <input id="pe-baseurl" class="form-input" value="${escapeHtml(curP.base_url || "")}" />
      </label>
      <label class="field-group">
        <span>API Key ${curP.masked_key ? `(当前已保存: ${escapeHtml(curP.masked_key)}，留空保持不变)` : ""}</span>
        <input id="pe-apikey" type="password" class="form-input" placeholder="${curP.masked_key || "粘贴 sk-... / AIza... 密钥"}" value="${escapeHtml(curP.api_key || "")}" />
      </label>
      <label class="field-group">
        <span>可用模型列表（逗号分隔，首项为默认模型）</span>
        <input id="pe-models" class="form-input" value="${escapeHtml((curP.models || []).join(", "))}" />
      </label>
      <div class="ping-row">
        <button id="btn-ping-prov" class="ghost-pill-btn" type="button">⚡ 保存并测试该平台连通性</button>
        ${curP.has_key ? `<button id="btn-clear-key" class="ghost-pill-btn" type="button">清除已存 Key</button>` : ""}
        <span id="ping-result-msg" style="font-size:12px;color:var(--text-secondary);"></span>
      </div>
    `;

    const syncProvFields = () => {
      curP.name = $("#pe-name").value.trim() || curP.name;
      curP.protocol = $("#pe-protocol").value;
      curP.base_url = $("#pe-baseurl").value.trim();
      const kVal = $("#pe-apikey").value.trim();
      if (kVal) curP.api_key = kVal;
      const mList = $("#pe-models").value.split(",").map((s) => s.trim()).filter(Boolean);
      if (mList.length) {
        curP.models = mList;
        curP.default_model = mList[0];
      }
    };
    ["#pe-name", "#pe-protocol", "#pe-baseurl", "#pe-apikey", "#pe-models"].forEach((sel) => {
      pEd.querySelector(sel).addEventListener("change", syncProvFields);
      pEd.querySelector(sel).addEventListener("input", syncProvFields);
    });

    pEd.querySelector("#btn-ping-prov").addEventListener("click", async () => {
      syncProvFields();
      const msgEl = $("#ping-result-msg");
      msgEl.textContent = "正在保存并连接测试…";
      await saveRouterConfig(false);
      const r = await fetch("/api/ping-provider", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ provider: curP.id, model: curP.default_model }),
      });
      const res = await r.json();
      msgEl.style.color = res.ok ? "var(--accent-ink)" : "var(--err-ink)";
      msgEl.textContent = res.ok
        ? `✓ 连通成功 (${res.latency_ms} ms · 回复: "${res.reply}")`
        : `✕ ${res.error}`;
      await bootstrap();
    });

    const clrBtn = pEd.querySelector("#btn-clear-key");
    if (clrBtn) {
      clrBtn.addEventListener("click", async () => {
        curP.api_key = "__CLEAR__";
        await saveRouterConfig(false);
        renderRouterModal();
      });
    }
  }

  // 4. Token Governor & Ledger Tab
  const gov = edits.token_governor;
  $("#input-token-budget").value = gov.per_run_token_budget ?? 200000;
  $("#input-max-out-tokens").value = gov.max_output_tokens ?? 8192;
  $("#input-auto-fallback").checked = gov.enable_auto_fallback !== false;
  if ($("#input-prefer-keychain")) {
    $("#input-prefer-keychain").checked = gov.prefer_macos_keychain !== false;
  }

  const tot = (rtr.ledger && rtr.ledger.totals) || {};
  $("#ledger-stats-grid").innerHTML = `
    <div class="stat-box green-highlight">
      <div class="stat-label">零 Token 确定性门禁拦截/执行</div>
      <div class="stat-val">${(tot.zero_token_deterministic_gates || 0).toLocaleString()} 次</div>
    </div>
    <div class="stat-box">
      <div class="stat-label">累计总消耗 Tokens</div>
      <div class="stat-val">${(tot.total_tokens || 0).toLocaleString()}</div>
    </div>
    <div class="stat-box">
      <div class="stat-label">深度推理 (Reasoning) Tokens</div>
      <div class="stat-val">${(tot.reasoning_tokens || 0).toLocaleString()}</div>
    </div>
    <div class="stat-box">
      <div class="stat-label">上下文缓存命中 (Cached)</div>
      <div class="stat-val">${(tot.cached_tokens || 0).toLocaleString()}</div>
    </div>
  `;

  const callsBox = $("#recent-calls-table");
  const recent = (rtr.ledger && rtr.ledger.recent_calls) || [];
  callsBox.innerHTML = recent.length
    ? recent
        .slice(0, 14)
        .map(
          (c) => `
        <div class="call-row">
          <span style="font-family:var(--font-mono);color:var(--text-muted);">${escapeHtml(c.time)}</span>
          <span><strong>${escapeHtml(c.role)}</strong> ${c.detail ? `· ${escapeHtml(c.detail)}` : ""}</span>
          <span style="font-family:var(--font-mono);">${escapeHtml(c.provider)} / ${escapeHtml(c.model)}</span>
          <span class="nav-tag" style="justify-self:end;">${c.kind === "0_token_gate" ? "0 Token 门禁" : `${c.total_tokens} tok`}</span>
        </div>`
        )
        .join("")
    : `<div style="color:var(--text-muted);">暂无调用记录。点击首页任一卡片即可体验。</div>`;
}

async function saveRouterConfig(closeAfter = true) {
  state.pendingEdits.token_governor.per_run_token_budget = Number($("#input-token-budget").value || 0);
  state.pendingEdits.token_governor.max_output_tokens = Number($("#input-max-out-tokens").value || 8192);
  state.pendingEdits.token_governor.enable_auto_fallback = $("#input-auto-fallback").checked;
  if ($("#input-prefer-keychain")) {
    state.pendingEdits.token_governor.prefer_macos_keychain = $("#input-prefer-keychain").checked;
  }

  const resp = await fetch("/api/config", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(state.pendingEdits),
  });
  const res = await resp.json();
  if (res.ok) {
    state.router = res.router;
    syncPendingFromRouter();
    renderChrome();
    $("#modal-save-status").textContent = "✓ 配置已安全写入本机 (0600)";
    if (closeAfter) {
      $("#router-modal-backdrop").classList.add("hidden");
    }
  }
}

/* ============================================================================
   File Attachment & Event Bindings
   ============================================================================ */
function setAttachment(filename, content) {
  state.attachedFile = { filename, content };
  $("#attachment-name").textContent = filename;
  $("#attachment-meta").textContent = `${content.split("\n").length} 行 · 只读预整编就绪`;
  $("#attachment-bar").classList.remove("hidden");
}

function clearAttachment() {
  state.attachedFile = null;
  $("#attachment-bar").classList.add("hidden");
  $("#file-upload-input").value = "";
}

function bindEvents() {
  // Sidebar collapse / expand
  $("#btn-collapse-sidebar").addEventListener("click", () => {
    $("#sidebar").classList.add("collapsed");
    $("#btn-expand-sidebar").classList.remove("hidden");
  });
  $("#btn-expand-sidebar").addEventListener("click", () => {
    $("#sidebar").classList.remove("collapsed");
    $("#btn-expand-sidebar").classList.add("hidden");
  });

  // Theme toggle
  $("#btn-toggle-theme").addEventListener("click", () => {
    const html = document.documentElement;
    html.dataset.theme = html.dataset.theme === "dark" ? "light" : "dark";
    try {
      localStorage.setItem("scidiscovery_theme", html.dataset.theme);
    } catch (_) {}
  });

  // Live Version-Refresh Badge (Topbar + Sidebar Brand Header)
  if ($("#btn-version-refresh")) {
    $("#btn-version-refresh").addEventListener("click", (e) => {
      triggerVersionRefresh(Boolean(e.shiftKey));
    });
  }
  if ($("#btn-sidebar-ver-refresh")) {
    $("#btn-sidebar-ver-refresh").addEventListener("click", (e) => {
      triggerVersionRefresh(Boolean(e.shiftKey));
    });
  }

  // New session reset
  $("#btn-new-session").addEventListener("click", () => {
    state.history = [];
    $("#messages-stream").innerHTML = "";
    $("#messages-stream").classList.add("hidden");
    $("#hero-empty").classList.remove("hidden");
    $("#artifact-drawer").classList.add("hidden");
    clearAttachment();
  });

  // Drawer controls
  $("#btn-close-drawer").addEventListener("click", () => $("#artifact-drawer").classList.add("hidden"));
  $("#btn-toggle-drawer").addEventListener("click", () => $("#artifact-drawer").classList.toggle("hidden"));
  $("#btn-export-drawer").addEventListener("click", exportActiveArtifact);
  $("#btn-copy-drawer").addEventListener("click", () => {
    const art = state.artifacts[state.activeArtifactId];
    if (!art) return;
    navigator.clipboard.writeText(art.code || art.markdown || "");
    $("#btn-copy-drawer").textContent = "已复制 ✓";
    setTimeout(() => ($("#btn-copy-drawer").textContent = "复制"), 1400);
  });
  $("#btn-verify-drawer-lean").addEventListener("click", () => {
    const art = state.artifacts[state.activeArtifactId];
    if (art && art.code) runQuickLeanDemo(art.code, art.title);
  });

  // Quick 0-Token actions (Sidebar + Hero Starter Cards)
  $$("[data-quick]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.dataset.quick;
      if (q === "compass_demo") runProblemCompassDemo("life_sciences_llps_noise");
      else if (q === "lecture_demo") runBilingualLectureDemo();
      else if (q === "p0_demo") runP0Demo();
      else if (q === "crucial_demo") runCrucialExperimentDemo();
      else if (q === "lean_demo") runQuickLeanDemo();
    });
  });

  $$("[data-starter]").forEach((card) => {
    card.addEventListener("click", () => {
      const st = card.dataset.starter;
      if (st === "compass_explore") {
        $("#compass-scope-bar").classList.remove("hidden");
        $("#run-mode-select").value = "compass";
        runProblemCompassDemo("life_sciences_llps_noise");
        $("#composer-input").placeholder =
          "在此输入您的实验物理或生命科学大方向（例如：T细胞受体动力学校对中的单细胞噪声机制 / 二维莫尔超晶格反常霍尔效应争议），按 Cmd+Enter 探索…";
      } else if (st === "bilingual_lecture") runBilingualLectureDemo();
      else if (st === "p0_curate") runP0Demo();
      else if (st === "crucial_exp") runCrucialExperimentDemo();
      else if (st === "lean_sandbox") runQuickLeanDemo();
      else if (st === "full_pipeline") {
        setAttachment("messy_ppms_lockin.dat", state.samples.chaotic_ppms_dat);
        $("#run-mode-select").value = "pipeline";
        $("#composer-input").value =
          "请先对该混乱磁输运实验数据进行 P0 有效区间预整编，随后推导满足 7D SI 量纲齐次的双体协同饱和主方程，锁定 0o444 LockedSpec.lean 并在 Lean 4 中完成无 sorry 形式化证明。";
        $("#composer-input").focus();
      }
    });
  });

  if ($("#btn-toggle-compass-bar")) {
    $("#btn-toggle-compass-bar").addEventListener("click", () => {
      const bar = $("#compass-scope-bar");
      const hidden = bar.classList.toggle("hidden");
      if (!hidden) {
        $("#run-mode-select").value = "compass";
        $("#compass-lab-input").focus();
      }
    });
  }
  $("#run-mode-select").addEventListener("change", (e) => {
    if (e.target.value === "compass") {
      $("#compass-scope-bar").classList.remove("hidden");
    }
  });

  $("#btn-open-rsi").addEventListener("click", openRSIInspector);

  // Router Modal triggers
  $("#btn-open-router").addEventListener("click", () => openRouterModal("tab-routing"));
  $("#btn-open-router-inline").addEventListener("click", () => openRouterModal("tab-providers"));
  $("#routing-strip").addEventListener("click", () => openRouterModal("tab-routing"));
  $("#btn-close-modal").addEventListener("click", () => $("#router-modal-backdrop").classList.add("hidden"));
  $("#btn-save-router").addEventListener("click", () => saveRouterConfig(true));

  $$(".modal-tab").forEach((b) => b.addEventListener("click", () => switchModalTab(b.dataset.tab)));

  $("#btn-add-custom-provider").addEventListener("click", () => {
    const cid = `custom_${Date.now().toString().slice(-4)}`;
    state.pendingEdits.providers[cid] = {
      id: cid,
      name: "新第三方 API 平台",
      protocol: "openai_compat",
      base_url: "https://api.example.com/v1",
      models: ["gpt-4.1", "deepseek-r1"],
      default_model: "gpt-4.1",
      badge: "API",
      custom: true,
    };
    state.selectedProviderId = cid;
    renderRouterModal();
  });

  $("#btn-reset-ledger").addEventListener("click", async () => {
    await fetch("/api/reset-ledger", { method: "POST" });
    await bootstrap();
    renderRouterModal();
  });

  // Attachments & drag-and-drop
  $("#btn-load-sample-dat").addEventListener("click", () => {
    if (state.samples) {
      setAttachment("messy_ppms_lockin.dat", state.samples.chaotic_ppms_dat);
    }
  });
  $("#btn-clear-attachment").addEventListener("click", clearAttachment);
  $("#file-upload-input").addEventListener("change", async (e) => {
    const f = e.target.files[0];
    if (!f) return;
    const text = await f.text();
    setAttachment(f.name, text);
  });

  const cBox = $("#composer-box");
  cBox.addEventListener("dragover", (e) => {
    e.preventDefault();
    cBox.style.borderColor = "var(--accent)";
  });
  cBox.addEventListener("dragleave", () => {
    cBox.style.borderColor = "";
  });
  cBox.addEventListener("drop", async (e) => {
    e.preventDefault();
    cBox.style.borderColor = "";
    const f = e.dataTransfer.files[0];
    if (f) setAttachment(f.name, await f.text());
  });

  // Send button & Cmd/Ctrl+Enter + Global macOS Shortcuts (⌘, / ⌘N / ⌘S / ⌘\ / ⌘⇧A / ⌘⇧L)
  $("#btn-send").addEventListener("click", () => sendPrompt());
  $("#composer-input").addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      sendPrompt();
    }
  });

  document.addEventListener("keydown", (e) => {
    const mod = e.metaKey || e.ctrlKey;
    if (!mod) return;
    if (e.key === ",") {
      e.preventDefault();
      openRouterModal("tab-routing");
    } else if (e.key.toLowerCase() === "n" && !e.shiftKey) {
      e.preventDefault();
      $("#btn-new-session").click();
    } else if (e.key.toLowerCase() === "s" && !e.shiftKey) {
      if (!$("#artifact-drawer").classList.contains("hidden")) {
        e.preventDefault();
        exportActiveArtifact();
      }
    } else if (e.key === "\\") {
      e.preventDefault();
      const sb = $("#sidebar");
      const collapsed = sb.classList.toggle("collapsed");
      $("#btn-expand-sidebar").classList.toggle("hidden", !collapsed);
    } else if (e.key.toLowerCase() === "r" && !e.altKey) {
      e.preventDefault();
      triggerVersionRefresh(Boolean(e.shiftKey));
    } else if (e.shiftKey && e.key.toLowerCase() === "a") {
      e.preventDefault();
      $("#artifact-drawer").classList.toggle("hidden");
    } else if (e.shiftKey && e.key.toLowerCase() === "l") {
      e.preventDefault();
      $("#btn-toggle-theme").click();
    }
  });

  // Native macOS unified titlebar drag & double-click zoom
  const bindMacWindowDrag = (el) => {
    if (!el) return;
    el.addEventListener("mousedown", (e) => {
      if (e.target.closest("button, input, select, textarea, a, label, .route-chip")) return;
      postMacBridge({ action: "startWindowDrag" });
    });
    el.addEventListener("dblclick", (e) => {
      if (e.target.closest("button, input, select, textarea, a, label, .route-chip")) return;
      postMacBridge({ action: "zoomWindow" });
    });
  };
  bindMacWindowDrag($("#mac-traffic-spacer"));
  bindMacWindowDrag($(".topbar"));
}

// Native macOS Menu Bar & Dock File Drop Command Receiver
window.macAppCommand = function (cmd, payload) {
  if (cmd === "new_session") $("#btn-new-session").click();
  else if (cmd === "open_settings") openRouterModal("tab-routing");
  else if (cmd === "open_providers") openRouterModal("tab-providers");
  else if (cmd === "open_ledger") openRouterModal("tab-ledger");
  else if (cmd === "export_artifact") exportActiveArtifact();
  else if (cmd === "toggle_sidebar") {
    const collapsed = $("#sidebar").classList.toggle("collapsed");
    $("#btn-expand-sidebar").classList.toggle("hidden", !collapsed);
  } else if (cmd === "toggle_drawer") $("#artifact-drawer").classList.toggle("hidden");
  else if (cmd === "toggle_theme") $("#btn-toggle-theme").click();
  else if (cmd === "run_p0") runP0Demo();
  else if (cmd === "run_crucial") runCrucialExperimentDemo();
  else if (cmd === "run_lean_verify") runQuickLeanDemo();
  else if (cmd === "run_lecture") runBilingualLectureDemo();
  else if (cmd === "run_compass") {
    $("#compass-scope-bar").classList.remove("hidden");
    $("#run-mode-select").value = "compass";
    runProblemCompassDemo("life_sciences_llps_noise");
  } else if (cmd === "open_rsi") openRSIInspector();
  else if (cmd === "refresh_version") triggerVersionRefresh(Boolean(payload && payload.force_restart));
  else if (cmd === "imported_file" && payload && payload.filename) {
    if (payload.filename.endsWith(".lean")) {
      runQuickLeanDemo(payload.content, payload.filename);
    } else {
      setAttachment(payload.filename, payload.content);
      runP0Demo({ filename: payload.filename, content: payload.content });
    }
  }
};

document.addEventListener("DOMContentLoaded", () => {
  bindEvents();
  bootstrap();
});
