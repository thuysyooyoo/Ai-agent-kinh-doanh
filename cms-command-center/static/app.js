const IS_LOCAL = ["127.0.0.1", "localhost", ""].includes(location.hostname);
const BRIDGE_URL_KEY = "erk_bridge_url";
const BRIDGE_TOKEN_KEY = "erk_bridge_token";

function parseBridgeHash() {
  const h = (location.hash || "").replace(/^#/, "");
  if (!h || (!h.includes("bridge=") && !h.includes("token="))) return;
  try {
    const params = new URLSearchParams(h);
    const bUrl = (params.get("bridge") || "").trim().replace(/\/+$/, "");
    const bTok = (params.get("token") || "").trim();
    if (bUrl && bTok) {
      localStorage.setItem(BRIDGE_URL_KEY, bUrl);
      localStorage.setItem(BRIDGE_TOKEN_KEY, bTok);
      history.replaceState(null, "", location.pathname + location.search);
    }
  } catch (_) {}
}
parseBridgeHash();

function getBridgeUrl() {
  if (IS_LOCAL) return "";
  return (localStorage.getItem(BRIDGE_URL_KEY) || "").trim().replace(/\/+$/, "");
}
function getBridgeToken() {
  if (IS_LOCAL) return "";
  return (localStorage.getItem(BRIDGE_TOKEN_KEY) || "").trim();
}
function isBridgeConnected() {
  return !IS_LOCAL && Boolean(getBridgeUrl() && getBridgeToken());
}
function isConnectedMode() {
  return IS_LOCAL || isBridgeConnected();
}
function apiUrl(path) {
  const base = getBridgeUrl();
  return base ? `${base}${path}` : path;
}
function withTokenQuery(path) {
  const tok = getBridgeToken();
  if (!tok) return path;
  const sep = path.includes("?") ? "&" : "?";
  return `${path}${sep}token=${encodeURIComponent(tok)}`;
}

const state = {
  automations: { sidecars: [], windows_tasks: [] },
  activeView: "home",
  reportsAll: [],
  lastResultSummary: "",
  lastCsvFile: "",
  lastModalMarkdown: "",
  reportModalData: null,
  reportView: "final",
  pendingConfirm: null,
  eventSource: null,
  sseConnected: false,
  sseFallbackTimer: null,
  pollTimer: null,
  pollFailCount: 0,
  lastFingerprint: null,
  sseDebounce: null,
  reportDebounce: null,
  pythonPollTimer: null,
  previewData: null,
  c360Data: null,
  c360Metric: "volume_m3",
  qqType: "LCL",
  lastQuoteCopyText: "",
  activeSubtab: "",
  lastOutlookData: null,
  lastOutlookJob: null,
  outlookExpandedCat: "",
  lastPreDocData: null,
  lastPreDocJob: null,
  editingPreDocIdx: -1,
  currentEmailEntryId: "",
  quotationUrl: "",
  authUser: null,
  libraryLoaded: false,
  libraryDocs: [],
};

const SUPA_URL = "https://ilnthvhyzgqyfavgyeoa.supabase.co";
const SUPA_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlsbnRodmh5emdxeWZhdmd5ZW9hIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTE0MDkxNDUsImV4cCI6MjEwNjk4NTE0NX0.B8NgRNCa6QF5xDuR0YYm9JFsxdXzG_iNouSxwHAWdi4";

const SUBTAB_MAP = {
  quantri: {
    taichinh: { id: "qt-taichinh", title: "Quản trị PKD — Tài chính PKD" },
    khachhang: { id: "qt-khachhang", title: "Quản trị PKD — Khách hàng" },
    nhansu: { id: "qt-nhansu", title: "Quản trị PKD — Nhân sự & P3" },
    baocao: { id: "qt-baocao", title: "Quản trị PKD — Báo cáo năm" },
    thuvien: { id: "qt-thuvien", title: "Quản trị PKD — Thư viện quy trình" },
  },
  marketing: {
    kenh: { id: "mk-kenh", title: "Marketing — Hiệu quả kênh" },
    pheu: { id: "mk-pheu", title: "Marketing — Phễu L0 - L1" },
    xephang: { id: "mk-xephang", title: "Marketing — Xếp hạng sale" },
    p3: { id: "mk-p3", title: "Marketing — KPI & P3 Marketing" },
    auto: { id: "mk-auto", title: "Marketing — Automation" },
  },
  kinhdoanh: {
    baogia: { id: "kd-baogia", title: "Kinh doanh — Báo giá & Ước tính giá" },
    outlook: { id: "kd-outlook", title: "Kinh doanh — Lọc mail support@" },
    xnk: { id: "kd-xnk", title: "Kinh doanh — Tra cứu chính sách XNK" },
    predoc: { id: "kd-predoc", title: "Kinh doanh — Pre-Doc Check CMS" },
    kho: { id: "kd-kho", title: "Kinh doanh — Kho CMS" },
    auto: { id: "kd-auto", title: "Kinh doanh — Automation" },
  },
  branding: {
    notes: { id: "br-notes", title: "Branding — Nhật ký ngày" },
    auto: { id: "br-auto", title: "Branding — Automation" },
  },
  hethong: {
    reports: { id: "ht-reports", title: "Hệ thống — Kho file báo cáo" },
    jobs: { id: "ht-jobs", title: "Hệ thống — Nhật ký lệnh" },
    auto: { id: "ht-auto", title: "Hệ thống — Automation khác" },
    connect: { id: "ht-connect", title: "Hệ thống — Kết nối" },
  },
};

const VIEWS = ["home", "quantri", "marketing", "kinhdoanh", "branding", "hethong"];
const VIEW_TITLES = {
  home: "Tổng quan",
  quantri: "Quản trị PKD",
  marketing: "Marketing & Phễu Lead",
  kinhdoanh: "Kinh doanh",
  branding: "Branding",
  hethong: "Hệ thống",
};
const SIDECAR_SECTION = {
  "eureka-cms-kho-hang-tuan": "kinhdoanh",
  "weekly-outlook-leads-scan": "kinhdoanh",
  "daily-notes-reminder": "branding",
  "idea-n": "branding",
  "idea-tk": "branding",
  keyword: "branding",
  "lp-k-hoch-ni-dung-tun": "branding",
  vbpl: "branding",
  "content-viral": "branding",
  "sn-xut-ni-dung-v-thm-nh-ni-dung": "branding",
  "write-branding": "branding",
  "phn-phi-lp-lch": "branding",
  "ng-b": "branding",
  "review-project": "branding",
  cleanup: "hethong",
  "writefb-e": "hethong",
};
const BRANDING_SUBGROUP = {
  "Nghiên cứu & lập lịch": ["lp-k-hoch-ni-dung-tun", "keyword", "vbpl", "idea-tk"],
  "Sản xuất & phân phối": [
    "content-viral",
    "sn-xut-ni-dung-v-thm-nh-ni-dung",
    "write-branding",
    "phn-phi-lp-lch",
    "ng-b",
  ],
  "Nhắc việc & review": ["daily-notes-reminder", "idea-n", "review-project"],
};
const WINTASK_SECTION = {
  Eureka_Export_Weekly_Radar: "kinhdoanh",
  Eureka_Marketing_Daily_9AM_Zalo: "marketing",
  WeChat_OneDrive_Zalo_5PM: "marketing",
  Eureka_Facebook_Groups_Daily_Zalo: "branding",
  Eureka_Facebook_Personal_Engagement_Daily: "branding",
  Eureka_Daily_Notes_Reminder_Zalo: "branding",
  Eureka_Daily_Task_Index_Update_9AM: "hethong",
};
const REPORT_SECTION = {
  cms_business: "kinhdoanh",
  branding_content: "branding",
  ops_reminders: "hethong",
};
const SECTION_LABELS = {
  home: "Tổng quan",
  quantri: "Quản trị PKD",
  marketing: "Marketing & Phễu Lead",
  kinhdoanh: "Kinh doanh",
  branding: "Branding",
  hethong: "Hệ thống",
};

function stripEmoji(s) {
  return String(s ?? "")
    .replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{25A0}-\u{25FF}\u{2300}-\u{23FF}\u{21A9}-\u{21FF}\u{FE0F}\u{200D}]/gu, "")
    .replace(/ {2,}/g, " ")
    .trim();
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function fmtNum(v) {
  const n = Number(v || 0);
  return Number.isFinite(n) ? n.toLocaleString("vi-VN") : "0";
}

function toast(msg, type = "info") {
  const box = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${type === "err" ? "toast-err" : type === "ok" ? "toast-ok" : ""}`;
  el.textContent = msg;
  box.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

function openModal(id) {
  document.getElementById(id).classList.remove("hidden");
}
function closeModal(id) {
  document.getElementById(id).classList.add("hidden");
  if (id === "modal-report") {
    state.reportModalData = null;
  }
}

/* ---------------- GFM MARKDOWN BLOCK RENDERER ---------------- */
function formatInlineMd(rawText) {
  let s = esc(rawText);
  // Restore intentional <br> line breaks inside markdown table cells
  s = s.replace(/&lt;br\s*\/?&gt;/gi, "<br/>");
  // Inline code first (protect content inside backticks)
  const codeTokens = [];
  s = s.replace(/`([^`]+)`/g, (_, inner) => {
    const idx = codeTokens.length;
    codeTokens.push(`<code>${inner}</code>`);
    return `@@CODE_${idx}@@`;
  });
  // Markdown links
  s = s.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  s = s.replace(/\[([^\]]+)\]\((file:\/\/\/[^\s)]+)\)/g, '<span class="md-file-pill" title="$2">$1</span>');
  // Bold & Italic
  s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>");
  // Restore code spans
  s = s.replace(/@@CODE_(\d+)@@/g, (_, idx) => codeTokens[Number(idx)] || "");
  return s;
}

function isTableSeparator(line) {
  const trimmed = line.trim();
  if (!trimmed.includes("|") || !trimmed.includes("-")) return false;
  const cells = splitTableRow(trimmed);
  return cells.length > 0 && cells.every((c) => /^:?-{2,}:?$/.test(c.trim()));
}

function splitTableRow(line) {
  let s = line.trim();
  if (s.startsWith("|")) s = s.slice(1);
  if (s.endsWith("|")) s = s.slice(0, -1);
  // Split on unescaped pipes
  const out = [];
  let cur = "";
  for (let i = 0; i < s.length; i++) {
    if (s[i] === "\\" && s[i + 1] === "|") {
      cur += "|";
      i++;
    } else if (s[i] === "|") {
      out.push(cur.trim());
      cur = "";
    } else {
      cur += s[i];
    }
  }
  out.push(cur.trim());
  return out;
}

function renderMarkdown(md) {
  if (!md || !md.trim()) {
    return "<p class='muted'>Chưa có nội dung báo cáo.</p>";
  }
  const lines = stripEmoji(md).replace(/\r\n/g, "\n").split("\n");
  const out = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i++;
      continue;
    }

    // 1. Code fence ```
    if (trimmed.startsWith("```")) {
      const codeLines = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      if (i < lines.length) i++;
      out.push(`<pre><code>${esc(codeLines.join("\n"))}</code></pre>`);
      continue;
    }

    // 2. GFM Table
    if (trimmed.includes("|") && i + 1 < lines.length && isTableSeparator(lines[i + 1])) {
      const headers = splitTableRow(trimmed);
      i += 2; // skip header + separator
      const rows = [];
      while (i < lines.length && lines[i].trim().includes("|") && lines[i].trim() !== "") {
        rows.push(splitTableRow(lines[i]));
        i++;
      }
      const thHtml = headers.map((h) => `<th>${formatInlineMd(h)}</th>`).join("");
      const tbHtml = rows
        .map((r) => {
          const tds = headers
            .map((_, idx) => `<td>${formatInlineMd(r[idx] ?? "")}</td>`)
            .join("");
          return `<tr>${tds}</tr>`;
        })
        .join("");
      out.push(
        `<div class="md-table-wrap"><table class="md-table"><thead><tr>${thHtml}</tr></thead><tbody>${tbHtml}</tbody></table></div>`
      );
      continue;
    }

    // 3. Horizontal rule
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      out.push("<hr/>");
      i++;
      continue;
    }

    // 4. Headings
    const hMatch = trimmed.match(/^(#{1,4})\s+(.*)$/);
    if (hMatch) {
      const lvl = hMatch[1].length;
      out.push(`<h${lvl}>${formatInlineMd(hMatch[2])}</h${lvl}>`);
      i++;
      continue;
    }

    // 5. Blockquote / GitHub Alert
    if (trimmed.startsWith(">")) {
      const qLines = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        qLines.push(lines[i].trim().replace(/^>\s?/, ""));
        i++;
      }
      const qRaw = qLines.join("\n");
      let cls = "md-quote";
      if (/\[!(WARNING|IMPORTANT)\]/i.test(qRaw)) cls += " md-warn";
      else if (/\[!(CAUTION|CRITICAL)\]/i.test(qRaw)) cls += " md-danger";
      const cleanQ = qRaw.replace(/\[![A-Z]+\]\s*/gi, "");
      out.push(`<div class="${cls}">${formatInlineMd(cleanQ).replace(/\n/g, "<br/>")}</div>`);
      continue;
    }

    // 6. Unordered list
    if (/^[-*+]\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^\s*[-*+]\s+/.test(lines[i])) {
        items.push(lines[i].trim().replace(/^[-*+]\s+/, ""));
        i++;
      }
      out.push(`<ul>${items.map((it) => `<li>${formatInlineMd(it)}</li>`).join("")}</ul>`);
      continue;
    }

    // 7. Ordered list
    if (/^\d+\.\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^\s*\d+\.\s+/.test(lines[i])) {
        items.push(lines[i].trim().replace(/^\d+\.\s+/, ""));
        i++;
      }
      out.push(`<ol>${items.map((it) => `<li>${formatInlineMd(it)}</li>`).join("")}</ol>`);
      continue;
    }

    // 8. Paragraph
    const pLines = [];
    while (
      i < lines.length &&
      lines[i].trim() !== "" &&
      !lines[i].trim().startsWith("#") &&
      !lines[i].trim().startsWith("```") &&
      !lines[i].trim().startsWith(">") &&
      !/^[-*+]\s+/.test(lines[i].trim()) &&
      !/^\d+\.\s+/.test(lines[i].trim()) &&
      !(lines[i].trim().includes("|") && i + 1 < lines.length && isTableSeparator(lines[i + 1]))
    ) {
      pLines.push(lines[i].trim());
      i++;
    }
    if (pLines.length) {
      out.push(`<p>${pLines.map(formatInlineMd).join("<br/>")}</p>`);
    } else {
      i++;
    }
  }

  return `<div class="md-view">${out.join("")}</div>`;
}

async function apiFetch(path, opts = {}) {
  const headers = { "Content-Type": "application/json", ...(opts.headers || {}) };
  const tok = getBridgeToken();
  if (tok) headers["X-Bridge-Token"] = tok;
  const resp = await fetch(apiUrl(path), {
    ...opts,
    headers,
  });
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    throw new Error(data.error || data.message || `HTTP ${resp.status}`);
  }
  return data;
}

/* ---------------- HEALTH & REALTIME SSE ---------------- */
function setPill(id, stateType, html, pulse = false) {
  const el = document.getElementById(id);
  if (!el) return;
  const cls =
    stateType === "ok"
      ? "pill-ok"
      : stateType === "err"
      ? "pill-err"
      : stateType === "warn"
      ? "pill-warn"
      : "pill-neutral";
  el.className = `pill ${cls}${pulse ? " pill-pulse" : ""}`;
  el.innerHTML = `<span class="dot"></span> ${html}`;
}

async function loadHealth() {
  if (!isConnectedMode() && state.previewData) {
    const data = state.previewData.health;
    setPill("pill-kho", "ok", `Kho CMS: <strong>Preview Mẫu</strong>`);
    setPill("pill-read", "ok", `Đọc/Xuất CMS: <strong>Preview Mẫu</strong>`);
    setPill("pill-agy", "ok", `Antigravity: <strong>Local Only</strong>`);
    setPill("pill-sse", "warn", `Realtime: <strong>Netlify Preview</strong>`);
    setPill("pill-alerts", "warn", `Đang chạy: <strong>0</strong> · Cảnh báo: <strong>${data.stats.alerts_count}</strong>`);
    const kRun = document.getElementById("kpi-running");
    const kAlt = document.getElementById("kpi-alerts");
    if (kRun) kRun.textContent = "0";
    if (kAlt) kAlt.textContent = String(data.stats.alerts_count || 0);
    return;
  }
  try {
    const data = await apiFetch("/api/health");
    const khoOk = data.cms_sessions?.warehouse_session?.ok;
    const readOk = data.cms_sessions?.read_session?.ok;
    const agyOk = data.agentapi_available;

    setPill("pill-kho", khoOk ? "ok" : "err", `Kho CMS: <strong>${khoOk ? "Đang kết nối" : "Hết phiên"}</strong>`);
    setPill("pill-read", readOk ? "ok" : "err", `Đọc/Xuất CMS: <strong>${readOk ? "Đang kết nối" : "Hết phiên"}</strong>`);
    setPill("pill-agy", agyOk ? "ok" : "err", `Antigravity: <strong>${agyOk ? "Sẵn sàng" : "Thiếu CLI"}</strong>`);

    const st = data.stats || {};
    const alertType = st.alerts_count > 0 ? "warn" : "ok";
    setPill(
      "pill-alerts",
      alertType,
      `Đang chạy: <strong>${st.running_jobs || 0}</strong> · Cảnh báo: <strong>${st.alerts_count || 0}</strong>`
    );
    const kRun = document.getElementById("kpi-running");
    const kAlt = document.getElementById("kpi-alerts");
    if (kRun) kRun.textContent = String(st.running_jobs || 0);
    if (kAlt) kAlt.textContent = String(st.alerts_count || 0);

    const lockEl = document.getElementById("write-lock-badge");
    if (data.active_write_job) lockEl.classList.remove("hidden");
    else lockEl.classList.add("hidden");
  } catch (err) {
    toast("Không tải được trạng thái hệ thống: " + err.message, "err");
    if (isBridgeConnected()) {
      setPill("pill-sse", "err", `Bridge: <strong>Mất kết nối Tunnel</strong>`);
    }
  }
}

function stopRealtimeTimers() {
  if (state.sseFallbackTimer) {
    clearTimeout(state.sseFallbackTimer);
    state.sseFallbackTimer = null;
  }
  if (state.pollTimer) {
    clearInterval(state.pollTimer);
    state.pollTimer = null;
  }
}

function scheduleRealtimeRefresh() {
  clearTimeout(state.sseDebounce);
  state.sseDebounce = setTimeout(() => {
    loadAutomations();
    loadJobs();
    loadReports();
    loadHealth();
    if (state.reportModalData?.conversation_id) {
      viewConversation(state.reportModalData.conversation_id, true);
    }
  }, 550);
}

async function pollFingerprintOnce() {
  if (!isConnectedMode()) return;
  try {
    const d = await apiFetch("/api/fingerprint");
    state.pollFailCount = 0;
    const runTxt = d.running_count > 0 ? ` (${d.running_count} đang chạy)` : "";
    setPill("pill-sse", "ok", `Realtime: <strong>Live${esc(runTxt)}</strong>`);
    if (state.lastFingerprint !== null && d.fingerprint !== state.lastFingerprint) {
      scheduleRealtimeRefresh();
    }
    state.lastFingerprint = d.fingerprint ?? null;
  } catch (_) {
    state.pollFailCount += 1;
    if (state.pollFailCount >= 3) {
      setPill("pill-sse", "warn", `Realtime: <strong>Đang nối lại...</strong>`);
    }
  }
}

function startRealtimePollFallback() {
  if (state.pollTimer || !isConnectedMode()) return;
  pollFingerprintOnce();
  state.pollTimer = setInterval(pollFingerprintOnce, 5000);
}

function connectRealtimeSSE() {
  if (!isConnectedMode()) return;
  stopRealtimeTimers();
  state.sseConnected = false;
  state.pollFailCount = 0;
  if (state.eventSource) {
    try {
      state.eventSource.close();
    } catch (_) {}
    state.eventSource = null;
  }
  // Cloudflare Quick Tunnel buffers/drops long-lived SSE streams; use fast /api/fingerprint polling directly over Bridge
  if (isBridgeConnected()) {
    startRealtimePollFallback();
    return;
  }
  const es = new EventSource(apiUrl(withTokenQuery("/api/events")));
  state.eventSource = es;

  es.onopen = () => {
    if (!state.sseConnected) {
      setPill("pill-sse", "ok", `Realtime: <strong>Live</strong>`);
    }
  };

  const handleAliveEvent = (ev, pulse = false) => {
    state.sseConnected = true;
    stopRealtimeTimers();
    const d = JSON.parse(ev.data || "{}");
    const runTxt = d.running_count > 0 ? ` (${d.running_count} đang chạy)` : "";
    setPill("pill-sse", "ok", `Realtime: <strong>Live${esc(runTxt)}</strong>`, pulse);
  };

  es.addEventListener("connected", (ev) => {
    handleAliveEvent(ev, false);
  });

  es.addEventListener("ping", (ev) => {
    handleAliveEvent(ev, false);
  });

  es.addEventListener("antigravity_update", (ev) => {
    handleAliveEvent(ev, true);
    scheduleRealtimeRefresh();
  });

  state.sseFallbackTimer = setTimeout(() => {
    if (!state.sseConnected && isConnectedMode()) {
      startRealtimePollFallback();
    }
  }, 7000);

  es.onerror = () => {
    state.sseConnected = false;
    if (state.pollTimer) {
      return;
    }
    setPill("pill-sse", "warn", `Realtime: <strong>Đang nối lại...</strong>`);
    if (!state.sseFallbackTimer) {
      state.sseFallbackTimer = setTimeout(() => {
        if (!state.sseConnected && isConnectedMode()) {
          startRealtimePollFallback();
        }
      }, 7000);
    }
  };
}

/* ---------------- COOKIE MODAL ---------------- */
document.getElementById("btn-open-cookie").addEventListener("click", () => {
  document.getElementById("cookie-status-msg").innerHTML = "";
  openModal("modal-cookie");
});

async function submitCookie() {
  const val = document.getElementById("cookie-input").value.trim();
  const msgEl = document.getElementById("cookie-status-msg");
  if (!val) {
    msgEl.innerHTML = `<span class="red-text">Vui lòng dán chuỗi Cookie CMS.</span>`;
    return;
  }
  msgEl.innerHTML = "Đang nạp & kiểm tra phiên với CMS...";
  try {
    const res = await apiFetch("/api/cms/cookie", {
      method: "POST",
      body: JSON.stringify({ cookie: val }),
    });
    if (res.ok) {
      msgEl.innerHTML = `<span class="green-text"><strong>Thành công!</strong> Cả 2 MCP Kho và Đọc/Xuất đã xác thực OK.</span>`;
      toast("Đã đồng bộ Cookie CMS thành công", "ok");
      loadHealth();
    } else {
      msgEl.innerHTML = `<span class="red-text">Cookie chưa hợp lệ hoặc đã hết hạn.</span>`;
    }
  } catch (err) {
    msgEl.innerHTML = `<span class="red-text">Lỗi: ${esc(err.message)}</span>`;
  }
}

/* ---------------- QUICK ACTIONS ---------------- */
function showResultPanel(title, subtitle, bodyHtml, { summaryText = "", csvFile = "" } = {}) {
  const panel = document.getElementById("result-panel");
  document.getElementById("result-title").textContent = title;
  document.getElementById("result-subtitle").textContent = subtitle;
  document.getElementById("result-body").innerHTML = bodyHtml;

  state.lastResultSummary = summaryText;
  state.lastCsvFile = csvFile;

  const btnTg = document.getElementById("btn-res-telegram");
  const btnCsv = document.getElementById("btn-res-csv");
  if (summaryText) btnTg.classList.remove("hidden");
  else btnTg.classList.add("hidden");
  if (csvFile) {
    btnCsv.href = apiUrl(withTokenQuery(`/api/downloads/file?name=${encodeURIComponent(csvFile)}`));
    btnCsv.classList.remove("hidden");
  } else {
    btnCsv.classList.add("hidden");
  }

  panel.classList.remove("hidden");
  panel.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

document.getElementById("btn-res-telegram").addEventListener("click", async () => {
  if (!state.lastResultSummary) return;
  try {
    await apiFetch("/api/telegram/send", {
      method: "POST",
      body: JSON.stringify({ text: state.lastResultSummary, attach_file: state.lastCsvFile || "" }),
    });
    toast("Đã gửi báo cáo sang Telegram!", "ok");
  } catch (err) {
    toast("Gửi Telegram thất bại: " + err.message, "err");
  }
});

function onAwardsModeChange() {
  const mode = document.getElementById("in-awards-mode").value;
  document.getElementById("aw-box-ranking").classList.toggle("hidden", mode !== "ranking");
  document.getElementById("aw-box-range").classList.toggle("hidden", mode !== "top_week" && mode !== "milestone");
  document.getElementById("aw-box-milestone").classList.toggle("hidden", mode !== "milestone");
  document.getElementById("aw-box-month").classList.toggle("hidden", mode !== "month_completed");
}

function switchQuickQuoteType(qtype) {
  const clean = String(qtype || "LCL").toUpperCase() === "FCL" ? "FCL" : "LCL";
  state.qqType = clean;
  document.getElementById("qq-lcl-box")?.classList.toggle("hidden", clean !== "LCL");
  document.getElementById("qq-fcl-box")?.classList.toggle("hidden", clean !== "FCL");
  document.querySelectorAll("#qq-type-tabs .tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.qtype === clean);
  });
}

function addQuickQuoteRow(def = {}) {
  const tbody = document.getElementById("qq-items-body");
  if (!tbody) return;
  const idx = tbody.children.length + 1;
  const cur = def.currency || "VND";
  const tr = document.createElement("tr");
  tr.innerHTML = `
    <td class="qq-idx">${idx}</td>
    <td><input type="text" data-qq="name" placeholder="Tên mặt hàng" value="${esc(def.name || "")}" /></td>
    <td><input type="number" data-qq="qty" value="${def.qty ?? 10}" min="0" step="1" /></td>
    <td><input type="number" data-qq="value" value="${def.value ?? 50000000}" min="0" step="1000" /></td>
    <td>
      <select data-qq="currency">
        <option value="VND" ${cur === "VND" ? "selected" : ""}>VND</option>
        <option value="USD" ${cur === "USD" ? "selected" : ""}>USD</option>
        <option value="RMB" ${cur === "RMB" ? "selected" : ""}>RMB</option>
      </select>
    </td>
    <td><input type="number" data-qq="tax_nk_pct" value="${def.tax_nk_pct ?? 0}" min="0" step="0.5" /></td>
    <td><input type="number" data-qq="tax_other_pct" value="${def.tax_other_pct ?? 0}" min="0" step="0.5" /></td>
    <td><input type="number" data-qq="vat_pct" value="${def.vat_pct ?? 8}" min="0" step="0.5" /></td>
    <td><button type="button" class="btn btn-ghost btn-sm" onclick="removeQuickQuoteRow(this)">Xóa</button></td>`;
  tbody.appendChild(tr);
}

function removeQuickQuoteRow(btn) {
  const tbody = document.getElementById("qq-items-body");
  if (!tbody) return;
  if (tbody.children.length <= 1) {
    toast("Cần tối thiểu 1 mặt hàng.", "err");
    return;
  }
  btn.closest("tr")?.remove();
  Array.from(tbody.children).forEach((row, i) => {
    const cell = row.querySelector(".qq-idx");
    if (cell) cell.textContent = String(i + 1);
  });
}

function readQuickQuoteItems() {
  const tbody = document.getElementById("qq-items-body");
  if (!tbody) return [];
  return Array.from(tbody.querySelectorAll("tr")).map((tr) => ({
    name: tr.querySelector('[data-qq="name"]')?.value?.trim() || "Mặt hàng",
    qty: Number(tr.querySelector('[data-qq="qty"]')?.value || 1),
    value: Number(tr.querySelector('[data-qq="value"]')?.value || 0),
    currency: tr.querySelector('[data-qq="currency"]')?.value || "VND",
    tax_nk_pct: Number(tr.querySelector('[data-qq="tax_nk_pct"]')?.value || 0),
    tax_other_pct: Number(tr.querySelector('[data-qq="tax_other_pct"]')?.value || 0),
    vat_pct: Number(tr.querySelector('[data-qq="vat_pct"]')?.value || 8),
  }));
}

function onXnkModeChange() {
  const mode = document.getElementById("in-xnk-mode")?.value || "local";
  document.getElementById("xnk-local-box")?.classList.toggle("hidden", mode !== "local");
  document.getElementById("xnk-nlm-box")?.classList.toggle("hidden", mode !== "notebooklm");
}

function copyQuickQuoteText() {
  if (!state.lastQuoteCopyText) return;
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(state.lastQuoteCopyText).then(
      () => toast("Đã copy báo giá vào clipboard!", "ok"),
      () => toast("Không thể tự copy — vui lòng bôi đen nội dung bên dưới.", "err")
    );
  } else {
    toast("Trình duyệt không hỗ trợ copy tự động.", "err");
  }
}

async function loadIntegrationsStatus(force = false) {
  const outBadge = document.getElementById("kd-outlook-badge");
  const nlmBadge = document.getElementById("kd-nlm-badge");
  const connOut = document.getElementById("conn-outlook-text");
  const connNlm = document.getElementById("conn-nlm-text");
  if (!isConnectedMode()) {
    if (outBadge) outBadge.textContent = "Cần Bridge Local";
    if (nlmBadge) nlmBadge.textContent = "Cần Bridge Local";
    if (connOut) connOut.innerHTML = "<span class='muted'>Chưa kết nối Bridge</span>";
    if (connNlm) connNlm.innerHTML = "<span class='muted'>Chưa kết nối Bridge</span>";
    return;
  }
  try {
    const res = await apiFetch(`/api/integrations/status${force ? "?force=1" : ""}`);
    const o = res.outlook || {};
    const n = res.notebooklm || {};
    const oTxt = o.ok ? `Outlook sẵn sàng (${fmtNum(o.total_items)} mail)` : `Outlook chưa sẵn sàng`;
    const nTxt = n.ok ? "NotebookLM sẵn sàng" : "NotebookLM hết phiên (đang dùng Kho nội bộ)";
    if (outBadge) outBadge.textContent = oTxt;
    if (nlmBadge) nlmBadge.textContent = nTxt;
    if (connOut) {
      connOut.innerHTML = o.ok
        ? `<span class="green-text"><strong>Sẵn sàng</strong> · ${esc(o.account || "")} (${fmtNum(o.total_items)} mail, mới nhất ${esc(o.newest_received || "-")})</span>`
        : `<span class="red-text"><strong>Chưa kết nối</strong> · ${esc(o.error || o.status || "Kiểm tra Outlook Classic trên máy")}</span>`;
    }
    if (connNlm) {
      connNlm.innerHTML = n.ok
        ? `<span class="green-text"><strong>Sẵn sàng</strong> · ${esc(n.message || "")}</span>`
        : `<span class="amber-text"><strong>Cần làm mới phiên Google</strong> · ${esc(n.message || "Bấm Đăng nhập NotebookLM")}</span>`;
    }
    if (force) toast("Đã cập nhật trạng thái Outlook & NotebookLM.", "ok");
  } catch (err) {
    if (force) toast("Kiểm tra kết nối thất bại: " + err.message, "err");
  }
}

async function triggerNlmLogin() {
  if (!isConnectedMode()) {
    return toast("Cần kết nối Bridge về máy công ty để mở cửa sổ đăng nhập NotebookLM.", "err");
  }
  try {
    const res = await apiFetch("/api/integrations/nlm-login", { method: "POST", body: "{}" });
    toast(res.message || "Đã bật trình duyệt đăng nhập NotebookLM trên máy công ty.", "ok");
  } catch (err) {
    toast("Không thể mở cửa sổ đăng nhập: " + err.message, "err");
  }
}

function openNlmCookieModal() {
  if (!isConnectedMode()) {
    return toast("Cần kết nối Bridge về máy công ty trước khi cập nhật Cookie NotebookLM.", "err");
  }
  const inp = document.getElementById("nlm-cookie-input");
  const st = document.getElementById("nlm-cookie-status");
  if (inp) inp.value = "";
  if (st) st.innerHTML = "";
  openModal("modal-nlm-cookie");
}

async function submitNlmCookie() {
  const inp = document.getElementById("nlm-cookie-input");
  const st = document.getElementById("nlm-cookie-status");
  const btn = document.getElementById("btn-save-nlm-cookie");
  const raw = (inp?.value || "").trim();
  if (!raw) {
    if (st) st.innerHTML = "<span class='red-text'>Vui lòng dán chuỗi Cookie hoặc Copy as cURL từ notebooklm.google.com.</span>";
    return;
  }
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Đang xác thực Cookie...";
  }
  if (st) st.innerHTML = "<span class='muted'>Đang nạp cookie vào nlm CLI và kiểm tra kết nối Google NotebookLM...</span>";
  try {
    const res = await apiFetch("/api/integrations/nlm-cookie", {
      method: "POST",
      body: JSON.stringify({ cookie: raw }),
    });
    if (!res.ok) throw new Error(res.error || "Cookie không hợp lệ.");
    if (st) st.innerHTML = `<span class="green-text"><strong>Thành công:</strong> ${esc(res.message || "Đã xác thực NotebookLM")}</span>`;
    toast(res.message || "Đã lưu & xác thực cookie NotebookLM!", "ok");
    await loadIntegrationsStatus(true);
    setTimeout(() => closeModal("modal-nlm-cookie"), 700);
  } catch (err) {
    if (st) st.innerHTML = `<span class="red-text">${esc(err.message)}</span>`;
    toast("Lỗi Cookie NLM: " + err.message, "err");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Lưu & Xác thực Cookie NLM";
    }
  }
}

/* ---------------- SUPABASE SHARED AUTH ---------------- */
function getStoredAuthUser() {
  const raw = localStorage.getItem("eureka_logged_in_user") || sessionStorage.getItem("eureka_logged_in_user");
  if (!raw) return null;
  try {
    const obj = JSON.parse(raw);
    return obj && obj.username ? obj : null;
  } catch (_) {
    return null;
  }
}

function updateSidebarUserUI() {
  const user = state.authUser || getStoredAuthUser();
  const bar = document.getElementById("sidebar-user-bar");
  const nameEl = document.getElementById("sidebar-user-name");
  if (user && bar && nameEl) {
    nameEl.textContent = user.displayName || user.username;
    bar.classList.remove("hidden");
  } else if (bar) {
    bar.classList.add("hidden");
  }
}

function initAuthGate() {
  const gate = document.getElementById("auth-gate");
  const bypassBtn = document.getElementById("btn-local-bypass");
  if (IS_LOCAL && bypassBtn) bypassBtn.classList.remove("hidden");
  const existing = getStoredAuthUser();
  if (existing) {
    state.authUser = existing;
    gate?.classList.add("hidden");
    updateSidebarUserUI();
    return true;
  }
  gate?.classList.remove("hidden");
  return false;
}

async function submitCommandCenterLogin(ev) {
  ev.preventDefault();
  const uEl = document.getElementById("auth-username");
  const pEl = document.getElementById("auth-password");
  const errEl = document.getElementById("auth-error-msg");
  const btn = document.getElementById("auth-submit-btn");
  const username = (uEl?.value || "").trim();
  const password = (pEl?.value || "").trim();
  if (!username || !password) return;

  errEl?.classList.add("hidden");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Đang xác thực Supabase...";
  }
  try {
    const email = username.includes("@") ? username : `${username.toLowerCase()}@eureka.local`;
    const resp = await fetch(`${SUPA_URL}/auth/v1/token?grant_type=password`, {
      method: "POST",
      headers: { apikey: SUPA_ANON_KEY, "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    if (!resp.ok) {
      throw new Error("Tên đăng nhập hoặc mật khẩu không chính xác!");
    }
    const authData = await resp.json();
    const userObj = {
      username,
      displayName: authData.user?.user_metadata?.displayName || username,
      role: authData.user?.user_metadata?.role || (username.toLowerCase() === "admin" ? "admin" : "user"),
    };
    localStorage.setItem("eureka_logged_in_user", JSON.stringify(userObj));
    sessionStorage.setItem("eureka_logged_in_user", JSON.stringify(userObj));
    if (authData.access_token) {
      localStorage.setItem("eureka_sb_access_token", authData.access_token);
      sessionStorage.setItem("eureka_sb_access_token", authData.access_token);
    }
    state.authUser = userObj;
    document.getElementById("auth-gate")?.classList.add("hidden");
    updateSidebarUserUI();
    toast(`Xin chào ${userObj.displayName}!`, "ok");
    await refreshAll();
    if (isConnectedMode()) connectRealtimeSSE();
  } catch (err) {
    if (errEl) {
      errEl.textContent = err.message || "Đăng nhập thất bại.";
      errEl.classList.remove("hidden");
    }
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Đăng nhập";
    }
  }
}

function bypassLocalAuth() {
  if (!IS_LOCAL) return;
  const userObj = { username: "local_pc", displayName: "Phiên nội bộ (127.0.0.1)", role: "admin" };
  sessionStorage.setItem("eureka_logged_in_user", JSON.stringify(userObj));
  state.authUser = userObj;
  document.getElementById("auth-gate")?.classList.add("hidden");
  updateSidebarUserUI();
  toast("Đã vào bằng phiên nội bộ máy công ty.", "ok");
  refreshAll();
  connectRealtimeSSE();
}

function logoutCommandCenter() {
  localStorage.removeItem("eureka_logged_in_user");
  localStorage.removeItem("eureka_sb_access_token");
  sessionStorage.removeItem("eureka_logged_in_user");
  sessionStorage.removeItem("eureka_sb_access_token");
  state.authUser = null;
  updateSidebarUserUI();
  document.getElementById("auth-gate")?.classList.remove("hidden");
}

/* ---------------- BÁO GIÁ IFRAME & SUB-TABS ---------------- */
function switchBaoGiaTab(tabName) {
  const isIframe = tabName !== "python";
  document.getElementById("bg-pane-iframe")?.classList.toggle("hidden", !isIframe);
  document.getElementById("bg-pane-python")?.classList.toggle("hidden", isIframe);
  document.querySelectorAll("#baogia-mode-tabs .tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.bgtab === (isIframe ? "iframe" : "python"));
  });
}

function applyQuotationUrl(url) {
  const clean = (url || "").trim();
  state.quotationUrl = clean;
  const inp = document.getElementById("in-quote-site-url");
  if (inp && inp.value !== clean) inp.value = clean;
  const wrap = document.getElementById("quote-iframe-wrap");
  const empty = document.getElementById("quote-iframe-empty");
  const frame = document.getElementById("quote-site-iframe");
  const linkBtn = document.getElementById("btn-open-quote-tab");
  if (clean) {
    if (frame && frame.src !== clean) frame.src = clean;
    wrap?.classList.remove("hidden");
    empty?.classList.add("hidden");
    if (linkBtn) {
      linkBtn.href = clean;
      linkBtn.classList.remove("hidden");
    }
  } else {
    wrap?.classList.add("hidden");
    empty?.classList.remove("hidden");
    linkBtn?.classList.add("hidden");
  }
}

async function loadAppConfig() {
  const localSaved = (localStorage.getItem("erk_quotation_site_url") || "").trim();
  if (localSaved) applyQuotationUrl(localSaved);
  if (!isConnectedMode()) return;
  try {
    const res = await apiFetch("/api/config");
    const url = (res.quotation_url || "").trim();
    if (url) {
      localStorage.setItem("erk_quotation_site_url", url);
      applyQuotationUrl(url);
    }
  } catch (_) {}
}

async function saveQuotationUrl() {
  const url = (document.getElementById("in-quote-site-url")?.value || "").trim();
  if (url && !/^https?:\/\//i.test(url)) {
    return toast("URL phải bắt đầu bằng https:// hoặc http://", "err");
  }
  localStorage.setItem("erk_quotation_site_url", url);
  applyQuotationUrl(url);
  if (isConnectedMode()) {
    try {
      await apiFetch("/api/config", { method: "POST", body: JSON.stringify({ quotation_url: url }) });
    } catch (err) {
      return toast("Lưu cấu hình lên server lỗi: " + err.message, "err");
    }
  }
  toast(url ? "Đã lưu link Trang Ước tính giá và tải khung hiển thị." : "Đã xóa URL trang Ước tính giá.", "ok");
}

function reloadQuoteIframe() {
  const frame = document.getElementById("quote-site-iframe");
  if (frame && state.quotationUrl) {
    frame.src = state.quotationUrl;
    toast("Đang tải lại Trang Ước tính giá...");
  }
}

function renderCustomer12mChart(metric = "volume_m3") {
  state.c360Metric = metric;
  const r = state.c360Data;
  if (!r || !r.monthly_chart_12m) return "";
  const series = r.monthly_chart_12m;
  const labelMap = {
    volume_m3: { title: "Thể tích (m³)", unit: "m³", color: "#0f766e" },
    weight_kg: { title: "Cân nặng (kg)", unit: "kg", color: "#2563eb" },
    orders: { title: "Số đơn hàng", unit: "đơn", color: "#d97706" },
  };
  const cfg = labelMap[metric] || labelMap.volume_m3;
  const maxVal = Math.max(...series.map((x) => Number(x[metric] || 0)), 1);

  const W = 720;
  const H = 210;
  const padL = 18;
  const padR = 14;
  const padT = 26;
  const padB = 34;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;
  const barSlot = plotW / series.length;
  const barW = Math.min(34, barSlot * 0.62);

  const bars = series
    .map((m, idx) => {
      const val = Number(m[metric] || 0);
      const bh = maxVal > 0 ? Math.max(val > 0 ? 4 : 0, (val / maxVal) * plotH) : 0;
      const x = padL + idx * barSlot + (barSlot - barW) / 2;
      const y = padT + plotH - bh;
      const valText =
        metric === "orders"
          ? fmtNum(val)
          : val >= 100
          ? fmtNum(Math.round(val))
          : val.toFixed(1);
      return `
        <g>
          <title>${esc(m.month)}: ${valText} ${cfg.unit} · ${m.orders} đơn · ${fmtNum(m.weight_kg)} kg · ${m.volume_m3} m³</title>
          <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="4" fill="${val > 0 ? cfg.color : '#e2e8f0'}" />
          ${val > 0 ? `<text x="${(x + barW / 2).toFixed(1)}" y="${(y - 5).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#0f172a">${valText}</text>` : ""}
          <text x="${(x + barW / 2).toFixed(1)}" y="${H - 12}" text-anchor="middle" font-size="10.5" fill="#475569">${esc(m.month)}</text>
        </g>`;
    })
    .join("");

  const total12Orders = series.reduce((s, x) => s + Number(x.orders || 0), 0);
  const total12Kg = series.reduce((s, x) => s + Number(x.weight_kg || 0), 0);
  const total12M3 = series.reduce((s, x) => s + Number(x.volume_m3 || 0), 0);

  return `
    <div class="chart-card">
      <div class="chart-head">
        <h4>Biến động lượng hàng 12 tháng gần nhất (${cfg.title}) · Tổng: ${fmtNum(total12Orders)} đơn · ${fmtNum(Math.round(total12Kg))} kg · ${total12M3.toFixed(2)} m³</h4>
        <div class="tabs">
          <button class="tab ${metric === "volume_m3" ? "active" : ""}" onclick="updateC360ChartMetric('volume_m3')">Thể tích (m³)</button>
          <button class="tab ${metric === "weight_kg" ? "active" : ""}" onclick="updateC360ChartMetric('weight_kg')">Cân nặng (kg)</button>
          <button class="tab ${metric === "orders" ? "active" : ""}" onclick="updateC360ChartMetric('orders')">Số đơn</button>
        </div>
      </div>
      <div class="chart-svg-wrap">
        <svg class="chart-svg" viewBox="0 0 ${W} ${H}">
          <line x1="${padL}" y1="${padT + plotH}" x2="${W - padR}" y2="${padT + plotH}" stroke="#cbd5e1" stroke-width="1" />
          ${bars}
        </svg>
      </div>
    </div>`;
}

function updateC360ChartMetric(metric) {
  const host = document.getElementById("c360-chart-host");
  if (host) host.innerHTML = renderCustomer12mChart(metric);
}

function buildWriteConfirmHtml(actionId, resOrJob, r) {
  const s = r.counts || r.summary || {};
  const kpiBoxes =
    typeof s === "object" && !Array.isArray(s)
      ? `<div class="kpi-row">${Object.entries(s)
          .map(([k, v]) => `<div class="kpi-box"><div class="kpi-lbl">${esc(k)}</div><div class="kpi-val">${fmtNum(v)}</div></div>`)
          .join("")}</div>`
      : "";
  const noteHtml = r.day31_note ? `<div class="alert-banner alert-warning">${esc(r.day31_note)}</div>` : "";
  const sumText = resOrJob.summary || r.summary || "";
  let extraHtml = "";
  if (actionId === "upgrade-vip-plus1" && Array.isArray(r.plan_rows)) {
    const previewRows = r.plan_rows
      .slice(0, 40)
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.customer_code)}</strong></td>
        <td>${esc(x.real_vip)} -&gt; <strong>${esc(x.target_vip)}</strong></td>
        <td><span class="badge">${esc(x.action)}</span></td>
        <td>${esc(x.start_date || "-")}</td>
        <td>${esc(x.reason)}</td>
      </tr>`
      )
      .join("");
    extraHtml = `
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>Mã KH</th><th>Nâng hạng</th><th>Phân loại</th><th>Ngày bắt đầu</th><th>Chi tiết</th></tr></thead><tbody>${previewRows}</tbody></table>
      </div>`;
  } else {
    extraHtml = `<pre style="max-height:260px;overflow:auto;background:#f8fafc;padding:10px;border:1px solid #e2e8f0;border-radius:8px;font-size:12px;">${esc(JSON.stringify(r, null, 2).slice(0, 6000))}</pre>`;
  }
  return `${noteHtml}${kpiBoxes}<p><strong>Tóm tắt:</strong> ${esc(sumText)}</p>${extraHtml}`;
}

function pollPythonJob(jobId, actionId, opts = {}) {
  if (state.pythonPollTimer) {
    clearTimeout(state.pythonPollTimer);
    state.pythonPollTimer = null;
  }
  const tick = async () => {
    try {
      const res = await apiFetch(`/api/jobs/${encodeURIComponent(jobId)}`);
      const job = res.job;
      if (!job) return;
      if (job.status === "RUNNING") {
        const msg = stripEmoji(job.summary || "Đang xử lý trực tiếp bằng Python...");
        if (opts.isWriteDryRun) {
          const el = document.getElementById("confirm-write-body");
          if (el) el.innerHTML = `<p><strong>Đang chạy Dry-Run bằng Python...</strong></p><p class="muted">${esc(msg)}</p>`;
        } else {
          const sub = document.getElementById("result-subtitle");
          if (sub) sub.textContent = msg;
        }
        state.pythonPollTimer = setTimeout(tick, 2000);
        return;
      }

      state.pythonPollTimer = null;
      if (job.status === "ERROR") {
        const errTxt = job.error || "Tác vụ Python gặp lỗi.";
        toast("Lỗi: " + errTxt, "err");
        if (opts.isWriteDryRun) {
          const el = document.getElementById("confirm-write-body");
          if (el) el.innerHTML = `<p class="red-text">${esc(errTxt)}</p>`;
        } else {
          showResultPanel(job.title || actionId, "Thực thi thất bại", `<p class="red-text">${esc(errTxt)}</p>`);
        }
        loadJobs();
        loadHealth();
        return;
      }

      const r = job.result || {};
      if (opts.isWriteDryRun) {
        state.pendingConfirm = { actionId, confirmToken: r.confirm_token || "" };
        document.getElementById("confirm-write-title").textContent = `Xác nhận 2 bước: ${stripEmoji(job.title)}`;
        document.getElementById("confirm-write-body").innerHTML = buildWriteConfirmHtml(actionId, job, r);
        toast("Đã hoàn tất Dry-Run bằng Python!", "ok");
      } else {
        renderDirectActionResult(actionId, r, job);
        toast("Đã hoàn tất xử lý bằng Python!", "ok");
      }
      loadJobs();
      loadReports();
      loadDownloads();
      loadHealth();
    } catch (err) {
      state.pythonPollTimer = setTimeout(tick, 3000);
    }
  };
  state.pythonPollTimer = setTimeout(tick, 1400);
}

async function viewPythonJobResult(jobId) {
  try {
    const res = await apiFetch(`/api/jobs/${encodeURIComponent(jobId)}`);
    const job = res.job;
    if (!job || !job.result) {
      return toast("Job này chưa có dữ liệu chi tiết để hiển thị.", "err");
    }
    renderDirectActionResult(job.action_id, job.result, job);
  } catch (err) {
    toast("Không tải được kết quả: " + err.message, "err");
  }
}

async function runReadAction(actionId) {
  if (!isConnectedMode()) {
    if (actionId === "customer-360" && state.previewData?.demo_customer_360) {
      const demo = state.previewData.demo_customer_360;
      renderDirectActionResult("customer-360", demo, { title: "Tra cứu 360° KH (Bản mẫu Netlify Preview)", summary: demo.pause_warning.message });
      return;
    }
    toast("Đang ở chế độ Preview tĩnh. Bấm 'Cấu hình Bridge' để nối về máy tính chạy CMS & Antigravity thật.", "err");
    return;
  }

  let payload = {};
  if (actionId === "shop-shipped-overdue") {
    payload = { months: Number(document.getElementById("in-overdue-months").value || 2) };
    showResultPanel(
      "Đang quét CMS...",
      "Vui lòng đợi 2-5 giây để kiểm tra công nợ từng đơn...",
      "<p>Đang gọi API <code>/order/search</code> &amp; <code>GetDebitOrder</code>...</p>"
    );
  } else if (actionId === "customer-awards") {
    const mode = document.getElementById("in-awards-mode").value;
    payload = {
      mode,
      complete_to_date: document.getElementById("in-awards-date").value.trim(),
      from_date: document.getElementById("in-awards-from").value.trim(),
      to_date: document.getElementById("in-awards-to").value.trim(),
      min_orders: Number(document.getElementById("in-awards-min").value || 2),
      milestone_note: document.getElementById("in-awards-note").value.trim(),
      month_check: document.getElementById("in-awards-month").value.trim(),
      force_refresh: Boolean(document.getElementById("in-awards-refresh")?.checked),
    };
    showResultPanel("Đang chạy Customer Awards 2026...", "Đang nạp dữ liệu CMS bằng Python trực tiếp...", "<p>Hệ thống đang tổng hợp trực tiếp từ CMS và chuẩn bị bảng kết quả + file CSV...</p>");
  } else if (actionId === "inbound-today") {
    payload = { date: document.getElementById("in-inbound-date").value.trim() };
    showResultPanel("Đang tải thống kê kho...", "", "<p>Đang gọi CMS...</p>");
  } else if (actionId === "daily-note") {
    const content = document.getElementById("in-note-content").value.trim();
    if (!content) return toast("Vui lòng nhập nội dung câu chuyện / sự kiện trong ngày.", "err");
    payload = {
      title: document.getElementById("in-note-title").value.trim(),
      content,
      lesson: document.getElementById("in-note-lesson").value.trim(),
      use_antigravity: document.getElementById("in-note-agy").checked,
    };
    showResultPanel("Đang lưu Nhật ký Ngày...", "", "<p>Đang xử lý lưu vào <code>daily_notes.md</code>...</p>");
  } else if (actionId === "customer-360") {
    const code = document.getElementById("in-cust-code").value.trim().toUpperCase();
    if (!code) return toast("Vui lòng nhập Mã khách hàng.", "err");
    payload = { customer_code: code };
    showResultPanel(`Đang tra cứu 360° KH ${code}...`, "", "<p>Đang kiểm tra VIP thực tế, công nợ quá hạn và lượng hàng 12 tháng...</p>");
  } else if (actionId === "profit-vip-ytd") {
    payload = {
      year: Number(document.getElementById("in-ytd-year").value || 2026),
      to_month: Number(document.getElementById("in-ytd-month").value || 12),
      force_refresh: Boolean(document.getElementById("in-ytd-refresh")?.checked),
    };
    showResultPanel("Đang tổng hợp LN Debit & % Tỷ suất LN/DT...", "Đang đọc & khử trùng dữ liệu CMS bằng Python...", "<p>Đang tải các khối dữ liệu từ <code>ExportOrderFinish</code> và <code>Doanh thu tính VIP</code> (không lấy LN Dashboard)...</p>");
  } else if (actionId === "quick-quote") {
    const items = readQuickQuoteItems();
    if (!items.length || items.every((x) => !x.value || x.value <= 0)) {
      return toast("Vui lòng nhập ít nhất 1 mặt hàng có giá trị > 0.", "err");
    }
    payload = {
      quote_type: state.qqType || "LCL",
      rate_usd: Number(document.getElementById("qq-rate-usd").value || 26500),
      rate_rmb: Number(document.getElementById("qq-rate-rmb").value || 3975),
      kho_tq: document.getElementById("qq-kho-tq").value,
      kho_vn: document.getElementById("qq-kho-vn").value,
      vip_level: document.getElementById("qq-vip").value,
      kg: Number(document.getElementById("qq-kg").value || 0),
      cbm: Number(document.getElementById("qq-cbm").value || 0),
      supplier_payment: Number(document.getElementById("qq-supplier-pay").value || 0),
      phi_vc_tq: Number(document.getElementById("qq-phi-vc-tq").value || 0),
      phi_khac_tq: Number(document.getElementById("qq-phi-khac-tq").value || 0),
      phi_khac_vn: Number(document.getElementById("qq-phi-khac-vn").value || 0),
      chiet_khau: Number(document.getElementById("qq-chiet-khau").value || 0),
      fcl_phi_nd_tq: Number(document.getElementById("qq-fcl-nd-tq").value || 0),
      fcl_phi_nd_vn: Number(document.getElementById("qq-fcl-nd-vn").value || 0),
      fcl_phi_ut: Number(document.getElementById("qq-fcl-ut").value || 0),
      fcl_phi_qt: Number(document.getElementById("qq-fcl-qt").value || 0),
      fcl_phi_vc_vn: Number(document.getElementById("qq-fcl-vc-vn").value || 0),
      items,
    };
    showResultPanel(`Đang tính Báo giá nhanh (${payload.quote_type})...`, "", "<p>Đang áp dụng bảng giá & công thức Phòng Kinh doanh bằng Python...</p>");
  } else if (actionId === "outlook-leads") {
    payload = {
      filter_source: document.getElementById("in-outlook-source")?.value || "support_group",
      account: document.getElementById("in-outlook-account").value.trim() || "thuyn@erktransport.com",
      mode: document.getElementById("in-outlook-mode").value,
      days: Number(document.getElementById("in-outlook-days").value || 7),
      merge_excel: Boolean(document.getElementById("in-outlook-merge")?.checked),
    };
    showResultPanel("Đang quét Outlook Classic...", "Đang đọc Inbox qua Python COM MAPI (không làm đổi trạng thái Đã đọc)...", "<p>Vui lòng đợi trong giây lát...</p>");
  } else if (actionId === "xnk-lookup") {
    const mode = document.getElementById("in-xnk-mode").value;
    const query = document.getElementById("in-xnk-query").value.trim();
    const question = document.getElementById("in-xnk-question").value.trim();
    if (mode === "local" && !query) return toast("Vui lòng nhập Tên hàng hóa hoặc Mã HS.", "err");
    if (mode === "notebooklm" && !question) return toast("Vui lòng nhập câu hỏi cần tra cứu NotebookLM.", "err");
    payload = {
      mode,
      query,
      scope: document.getElementById("in-xnk-scope").value,
      notebook_key: document.getElementById("in-xnk-notebook").value,
      question,
    };
    showResultPanel(
      mode === "notebooklm" ? "Đang hỏi NotebookLM..." : "Đang tra cứu Kho Chính sách XNK...",
      "Đang xử lý bằng Python...",
      "<p>Đang đối chiếu biểu thuế VN 2026, QCVN rủi ro và quy định xuất khẩu Trung Quốc...</p>"
    );
  } else if (actionId === "pre-doc-check") {
    payload = {
      scope: document.getElementById("in-predoc-scope").value,
      include_has_car_no_file: Boolean(document.getElementById("in-predoc-inc-car")?.checked),
    };
    showResultPanel("Đang quét Pre-Doc Check trên CMS...", "Đang đối chiếu đơn đã chốt thông tin chưa vào tờ khai/lô/xe...", "<p>Đang gọi CMS API và tải danh mục từng mục hàng cho Phòng Doc...</p>");
  } else if (actionId === "marketing-channels") {
    payload = {
      month: Number(document.getElementById("in-mk-ch-month").value || 11),
      year: Number(document.getElementById("in-mk-ch-year").value || 2026),
    };
    showResultPanel("Đang tổng hợp Hiệu quả kênh Marketing...", "Đang kết nối Meta Graph API, CMS Contact & Excel 2026...", "<p>Đang tải số liệu Facebook Live, Zalo CMS và báo cáo kênh...</p>");
  } else if (actionId === "marketing-funnel") {
    payload = {
      from_date: document.getElementById("in-mk-fn-from").value.trim(),
      to_date: document.getElementById("in-mk-fn-to").value.trim(),
      channel: document.getElementById("in-mk-fn-channel").value || "ALL",
      sale: document.getElementById("in-mk-fn-sale").value.trim(),
      pkd: document.getElementById("in-mk-fn-pkd")?.value || "ALL",
      force_refresh: Boolean(document.getElementById("in-mk-fn-refresh")?.checked),
    };
    showResultPanel("Đang phân tích Phễu Contact L0 -> L1...", "Đang đối chiếu Contact RAW (L0) và Tài khoản chính thức (L1) trên CMS...", "<p>Vui lòng đợi vài giây...</p>");
  } else if (actionId === "marketing-sale-ranking") {
    payload = {
      from_date: document.getElementById("in-mk-rk-from").value.trim(),
      to_date: document.getElementById("in-mk-rk-to").value.trim(),
      min_l0: Number(document.getElementById("in-mk-rk-min").value || 1),
      pkd: document.getElementById("in-mk-rk-pkd")?.value || "ALL",
      force_refresh: Boolean(document.getElementById("in-mk-rk-refresh")?.checked),
    };
    showResultPanel("Đang xếp hạng Sale chốt từ L0...", "Đang tính tỷ lệ L0 -> L1 và tốc độ chuyển đổi từng Sale trên CMS...", "<p>Vui lòng đợi vài giây...</p>");
  } else if (actionId === "marketing-p3") {
    payload = {
      month: Number(document.getElementById("in-mk-p3-month").value || 11),
      year: Number(document.getElementById("in-mk-p3-year").value || 2026),
      force_refresh: Boolean(document.getElementById("in-mk-p3-refresh")?.checked),
    };
    showResultPanel(
      "Đang trích xuất CMS & Tính điểm P3 Marketing...",
      "Đang tải Lợi nhuận Cty & MKT, KH mới, Giữ chân KH, L0->L1 & View TB Facebook/YouTube/TikTok...",
      "<p>Vui lòng đợi 5-10 giây...</p>"
    );
  } else if (actionId === "quantri-p3-pkd") {
    payload = {
      month: Number(document.getElementById("in-qt-p3-month").value || 11),
      year: Number(document.getElementById("in-qt-p3-year").value || 2026),
      pkd: document.getElementById("in-qt-p3-pkd")?.value || "ALL",
      force_refresh: Boolean(document.getElementById("in-qt-p3-refresh")?.checked),
    };
    showResultPanel(
      "Đang tổng hợp KPI PKD & Đánh giá P3 Quản lý...",
      "Đang trích xuất Lợi nhuận (Doanh số) theo PKD, Sale NVKD, Giữ chân KH, L0->L1 & file Đánh giá P3 HR...",
      "<p>Vui lòng đợi 5-15 giây...</p>"
    );
  } else if (actionId === "quantri-report-v22") {
    payload = {
      year: Number(document.getElementById("in-qt-v22-year").value || 2026),
      to_month: Number(document.getElementById("in-qt-v22-tomonth").value || 12),
      pkd: document.getElementById("in-qt-v22-pkd")?.value || "ALL",
      force_refresh: Boolean(document.getElementById("in-qt-v22-refresh")?.checked),
    };
    showResultPanel(
      "Đang tổng hợp Báo cáo năm v22 & Xuất Excel đa sheet...",
      "Đang tổng hợp dữ liệu CMS các tháng T01..T" + String(payload.to_month).padStart(2, "0") + "/" + payload.year + " và dựng workbook 5 sheet...",
      "<p>Vui lòng đợi trong giây lát...</p>"
    );
  }

  try {
    const res = await apiFetch(`/api/actions/${actionId}`, {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (res.async) {
      const isPy = res.engine === "python" || res.job?.engine === "python";
      if (isPy) {
        toast(`Đang chạy Python trực tiếp (Job ${res.job.job_id})`, "ok");
        showResultPanel(
          res.job.title,
          `Đang xử lý bằng Python... · Job ID: ${res.job.job_id}`,
          `<p>Đang tính toán trực tiếp trên Python. Kết quả và nút tải CSV sẽ tự động hiển thị ngay khi xong.</p>`
        );
        pollPythonJob(res.job.job_id, actionId);
      } else {
        toast(`Đã khởi chạy ngầm qua Antigravity (Job ${res.job.job_id})`, "ok");
        showResultPanel(
          res.job.title,
          `Đang chạy ngầm qua Antigravity · Job ID: ${res.job.job_id}`,
          `<p>Hệ thống đang chạy ngầm trong phiên Antigravity. Trạng thái sẽ tự động đẩy lên Realtime.</p>`
        );
      }
      if (actionId === "daily-note") {
        document.getElementById("in-note-title").value = "";
        document.getElementById("in-note-content").value = "";
        document.getElementById("in-note-lesson").value = "";
      }
      loadJobs();
      return;
    }

    renderDirectActionResult(actionId, res.result, res.job);
    if (actionId === "daily-note") {
      document.getElementById("in-note-title").value = "";
      document.getElementById("in-note-content").value = "";
      document.getElementById("in-note-lesson").value = "";
    }
    loadJobs();
    loadReports();
    loadDownloads();
  } catch (err) {
    toast("Lỗi thực thi: " + err.message, "err");
    showResultPanel("Lỗi thực thi", actionId, `<p class="red-text">${esc(err.message)}</p>`);
    loadJobs();
  }
}

function renderDirectActionResult(actionId, r, job) {
  if (actionId === "shop-shipped-overdue") {
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Tổng trạng thái 7</div><div class="kpi-val">${fmtNum(r.total_status7)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Quá ${r.months} tháng (&le; ${esc(r.cutoff_date)})</div><div class="kpi-val">${fmtNum(r.overdue_count)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Phát sinh Debit &gt; 0</div><div class="kpi-val">${fmtNum(r.has_debit_count)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Còn dư nợ chưa thu hết</div><div class="kpi-val red-text">${fmtNum(r.unpaid_count)} đơn · ${fmtNum(r.sum_remain)} đ</div></div>
      </div>`;
    const khRows = (r.by_customer || [])
      .map(
        (c) => `
      <tr>
        <td><strong>${esc(c.customer_code)}</strong></td>
        <td>${esc(c.sale)}</td>
        <td class="num">${fmtNum(c.orders)}</td>
        <td class="num">${fmtNum(c.unpaid_orders)}</td>
        <td class="num">${fmtNum(c.debit)}</td>
        <td class="num ${c.remain > 0 ? "red-text" : ""}"><strong>${fmtNum(c.remain)}</strong></td>
      </tr>`
      )
      .join("");
    const ordRows = (r.orders || [])
      .slice(0, 80)
      .map(
        (o, idx) => `
      <tr>
        <td>${idx + 1}</td>
        <td><a href="${esc(o.cms_link)}" target="_blank">${esc(o.order_code)}</a></td>
        <td>${esc(o.customer_code)}</td>
        <td>${esc(o.sale)}</td>
        <td>${esc(o.shop_delivery_date || o.order_date)}</td>
        <td class="num">${fmtNum(o.overdue_days)}d</td>
        <td class="num">${fmtNum(o.debit_total_money)}</td>
        <td class="num ${o.remain_money > 0 ? "red-text" : ""}">${fmtNum(o.remain_money)}</td>
      </tr>`
      )
      .join("");
    const html = `
      ${kpis}
      <h4>Theo Khách hàng (${(r.by_customer || []).length} KH)</h4>
      <div class="table-wrap max-h" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Mã KH</th><th>Sale</th><th class="num">Số đơn</th><th class="num">Đơn còn nợ</th><th class="num">Tổng Debit</th><th class="num">Còn nợ</th></tr></thead><tbody>${khRows}</tbody></table>
      </div>
      <h4>Chi tiết đơn (hiển thị tối đa 80/${(r.orders || []).length} đơn — tải CSV để xem đủ)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>#</th><th>Mã đơn</th><th>KH</th><th>Sale</th><th>Ngày Shop phát</th><th class="num">Quá hạn</th><th class="num">Debit</th><th class="num">Còn nợ</th></tr></thead><tbody>${ordRows}</tbody></table>
      </div>`;
    showResultPanel(job.title, job.summary, html, { summaryText: job.summary, csvFile: r.csv_file });
    return;
  }

  if (actionId === "inbound-today") {
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Ngày</div><div class="kpi-val">${esc(r.date)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Mã kiện / Số kiện</div><div class="kpi-val">${fmtNum(r.total_record)} / ${fmtNum(r.total_package)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng cân nặng</div><div class="kpi-val">${fmtNum(r.total_weight_kg)} kg</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng thể tích</div><div class="kpi-val">${fmtNum(r.total_volume_m3)} m³</div></div>
      </div>`;
    const rows =
      (r.by_status_today || [])
        .map(
          (s) =>
            `<tr><td>${esc(s.status_name)}</td><td class="num">${fmtNum(s.records)}</td><td class="num">${fmtNum(s.packages)}</td><td class="num">${fmtNum(s.weight_kg)}</td><td class="num">${fmtNum(s.volume_m3)}</td></tr>`
        )
        .join("") || "<tr><td colspan='5' class='muted'>Không có kiện phát sinh trong ngày này.</td></tr>";
    showResultPanel(
      job.title,
      job.summary,
      `${kpis}<div class="table-wrap"><table class="data-table"><thead><tr><th>Trạng thái</th><th class="num">Mã kiện</th><th class="num">Số kiện</th><th class="num">Kg</th><th class="num">m³</th></tr></thead><tbody>${rows}</tbody></table></div>`,
      { summaryText: job.summary }
    );
    return;
  }

  if (actionId === "daily-note") {
    showResultPanel(
      job.title,
      `Đã lưu vào ${r.file_path}`,
      `<div class="alert-banner alert-ok">Đã lưu câu chuyện "<strong>${esc(r.title)}</strong>" vào mục <code>Ngày ${esc(r.date)}</code> trong <code>daily_notes.md</code>.</div>`
    );
    return;
  }

  if (actionId === "customer-360") {
    state.c360Data = r;
    const vr = r.vip_revenue || {};
    const pw = r.pause_warning || {};
    const pwCls = pw.level === "danger" ? "alert-danger" : pw.level === "warning" ? "alert-warning" : "alert-ok";
    const pwText = pw.level === "danger" ? "Nguy cơ cao:" : pw.level === "warning" ? "Cần chú ý:" : "Ổn định:";
    const kpis = `
      <div class="alert-banner ${pwCls}"><strong>${pwText}</strong> ${esc(stripEmoji(pw.message || ""))}</div>
      <div class="kpi-row">
        <div class="kpi-box">
          <div class="kpi-lbl">Hạng VIP thực tế (${vr.year || ""})</div>
          <div class="kpi-val green-text">${esc(vr.vip_real || "N/A")}</div>
          <div class="muted">Năm trước: ${esc(vr.level_old || "-")} · Năm nay: ${esc(vr.level_now || "-")}</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Tổng DT tính VIP hiện tại</div>
          <div class="kpi-val">${fmtNum(vr.total_revenue_now || 0)} đ</div>
          <div class="muted">Năm trước: ${fmtNum(vr.total_revenue_old || 0)} đ</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Công nợ hiện tại</div>
          <div class="kpi-val ${r.current_debt_vnd > 0 ? "red-text" : "green-text"}">${fmtNum(r.current_debt_vnd || 0)} đ</div>
          <div class="muted">Số dư ví: ${fmtNum(r.balance_available || 0)} đ · Hạn nợ: ${r.debit_grace_days || 5} ngày</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Số đơn bị nợ quá hạn</div>
          <div class="kpi-val ${r.overdue_debt_count > 0 ? "red-text" : "green-text"}">${fmtNum(r.overdue_debt_count || 0)} đơn</div>
          <div class="muted">Trên tổng ${fmtNum(r.debt_orders_count || 0)} đơn còn dư nợ${r.debt_scan_truncated ? " (quét 40 đơn gần nhất)" : ""}</div>
        </div>
      </div>`;

    const debtRows = (r.debt_orders || [])
      .map(
        (d) => `
      <tr>
        <td><a href="${esc(d.cms_link)}" target="_blank">${esc(d.order_code)}</a></td>
        <td>${esc(d.status_name)}</td>
        <td>${esc(d.order_date)}</td>
        <td class="num">${fmtNum(d.total_money)}</td>
        <td class="num">${fmtNum(d.pay_money)}</td>
        <td class="num red-text"><strong>${fmtNum(d.remain)}</strong></td>
        <td>${d.is_overdue_debt ? `<span class="badge badge-write">Quá hạn ${d.overdue_days}d</span>` : `<span class="badge badge-dry">Trong hạn</span>`}</td>
      </tr>`
      )
      .join("");

    showResultPanel(
      job.title,
      `Khách hàng ${r.customer_code} (${r.full_name || "-"}) · Sale: ${r.sale || "-"}`,
      `${kpis}
      <div id="c360-chart-host">${renderCustomer12mChart(state.c360Metric || "volume_m3")}</div>
      <h4>Chi tiết các đơn còn công nợ (${(r.debt_orders || []).length} đơn)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>Mã đơn</th><th>Trạng thái</th><th>Đặt xong</th><th class="num">Tổng bảng phí</th><th class="num">Đã trả</th><th class="num">Còn nợ</th><th>Tình trạng nợ</th></tr></thead><tbody>${debtRows || "<tr><td colspan='7' class='muted'>Không có đơn nào còn dư nợ.</td></tr>"}</tbody></table>
      </div>`,
      { summaryText: job.summary }
    );
    return;
  }

  if (actionId === "profit-vip-ytd") {
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Tổng KH phát sinh</div><div class="kpi-val">${fmtNum(r.customer_count)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Đơn hoàn thành (Debit)</div><div class="kpi-val">${fmtNum(r.unique_orders)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng Doanh thu</div><div class="kpi-val">${fmtNum(r.total_revenue_vnd)} đ</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng LN Debit · Tỷ suất</div><div class="kpi-val green-text">${fmtNum(r.total_profit_debit_vnd)} đ (${esc(r.overall_margin_pct ?? 0)}%)</div></div>
      </div>`;
    const mRows = (r.monthly || [])
      .map(
        (m) => `
      <tr>
        <td><strong>${esc(m.label)}</strong></td>
        <td class="num">${fmtNum(m.orders)}</td>
        <td class="num">${fmtNum(m.revenue_vnd)}</td>
        <td class="num"><strong>${fmtNum(m.profit_debit_vnd)}</strong></td>
        <td class="num">${esc(m.margin_pct)}%</td>
      </tr>`
      )
      .join("");
    const cRows = (r.top_customers || [])
      .slice(0, 50)
      .map(
        (c, i) => `
      <tr>
        <td>${i + 1}</td>
        <td><strong>${esc(c.customer_code)}</strong></td>
        <td>${esc(c.sale || "-")}</td>
        <td class="num">${fmtNum(c.orders)}</td>
        <td class="num">${fmtNum(c.revenue_vnd)}</td>
        <td class="num"><strong>${fmtNum(c.profit_debit_vnd)}</strong></td>
        <td class="num">${c.margin_pct !== null && c.margin_pct !== undefined ? `${esc(c.margin_pct)}%` : "-"}</td>
      </tr>`
      )
      .join("");
    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}
      <h4>Theo từng tháng (nguồn Debit chuẩn, không lấy Dashboard)</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Tháng</th><th class="num">Số đơn</th><th class="num">Doanh thu (VNĐ)</th><th class="num">LN Debit (VNĐ)</th><th class="num">% LN / DT</th></tr></thead><tbody>${mRows}</tbody></table>
      </div>
      <h4>Top Khách hàng theo LN Debit (hiển thị tối đa 50/${fmtNum(r.customer_count)} KH — tải CSV để xem đủ)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Sale báo giá</th><th class="num">Số đơn</th><th class="num">Doanh thu</th><th class="num">LN Debit</th><th class="num">% LN/DT</th></tr></thead><tbody>${cRows}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "customer-awards") {
    const mode = r.mode || "ranking";
    if (mode === "milestone") {
      const kpis = `
        <div class="kpi-row">
          <div class="kpi-box"><div class="kpi-lbl">Giai đoạn đặt hàng xong</div><div class="kpi-val">${esc(r.from_date)} - ${esc(r.to_date)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Tổng KH đạt mốc (&gt;= ${r.min_orders} đơn)</div><div class="kpi-val green-text">${fmtNum(r.total_qualified)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Nhóm 1 (đúng ${r.min_orders} đơn)</div><div class="kpi-val">${fmtNum(r.exact_count)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Nhóm 2 (từ ${Number(r.min_orders) + 1} đơn trở lên)</div><div class="kpi-val">${fmtNum(r.above_count)}</div></div>
        </div>`;
      const mkRows = (arr) =>
        (arr || [])
          .map(
            (x, i) => `
          <tr>
            <td>${i + 1}</td>
            <td><strong>${esc(x.customer_code)}</strong></td>
            <td>${esc(x.masked_name || "-")}</td>
            <td>${esc(x.vip)}</td>
            <td>${esc(x.sale || "-")}</td>
            <td class="num"><strong>${fmtNum(x.order_count)}</strong></td>
            <td><code>${esc(x.order_codes)}</code></td>
          </tr>`
          )
          .join("") || "<tr><td colspan='7' class='muted'>Không có khách hàng nào trong nhóm này.</td></tr>";
      showResultPanel(
        job.title,
        r.summary || job.summary,
        `${kpis}
        <h4>Nhóm 1: Đúng ${r.min_orders} đơn (${fmtNum(r.exact_count)} KH)</h4>
        <div class="table-wrap max-h" style="margin-bottom:14px">
          <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Tên KH (che)</th><th>VIP</th><th>Sale</th><th class="num">Số đơn</th><th>Danh sách mã đơn</th></tr></thead><tbody>${mkRows(r.group_exact)}</tbody></table>
        </div>
        <h4>Nhóm 2: Từ ${Number(r.min_orders) + 1} đơn trở lên (${fmtNum(r.above_count)} KH)</h4>
        <div class="table-wrap max-h">
          <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Tên KH (che)</th><th>VIP</th><th>Sale</th><th class="num">Số đơn</th><th>Danh sách mã đơn</th></tr></thead><tbody>${mkRows(r.group_above)}</tbody></table>
        </div>`,
        { summaryText: r.summary || job.summary, csvFile: r.csv_file }
      );
      return;
    }

    if (mode === "month_completed") {
      const kpis = `
        <div class="kpi-row">
          <div class="kpi-box"><div class="kpi-lbl">Tháng hoàn thành</div><div class="kpi-val">${esc(r.month_check)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Đơn hoàn thành (đặt từ 01/10)</div><div class="kpi-val">${fmtNum(r.total_orders)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Số Khách hàng</div><div class="kpi-val">${fmtNum(r.total_customers)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Tổng Phí DV VIP</div><div class="kpi-val green-text">${fmtNum(r.total_fee_vnd)} đ</div></div>
        </div>`;
      const rows = (r.rows || [])
        .map(
          (x) => `
        <tr>
          <td>${x.rank}</td>
          <td><strong>${esc(x.customer_code)}</strong></td>
          <td>${esc(x.masked_name || "-")}</td>
          <td>${esc(x.vip)}</td>
          <td class="num"><strong>${fmtNum(x.orders)}</strong></td>
          <td class="num">${fmtNum(x.weight_kg)}</td>
          <td class="num">${esc(x.volume_m3)}</td>
          <td class="num"><strong>${fmtNum(x.fee_vnd)}</strong></td>
          <td><code>${esc(x.order_codes)}</code></td>
        </tr>`
        )
        .join("");
      showResultPanel(
        job.title,
        r.summary || job.summary,
        `${kpis}<div class="table-wrap max-h"><table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Tên KH (che)</th><th>VIP</th><th class="num">Số đơn</th><th class="num">Kg</th><th class="num">m³</th><th class="num">Phí DV VIP</th><th>Mã đơn hoàn thành</th></tr></thead><tbody>${rows}</tbody></table></div>`,
        { summaryText: r.summary || job.summary, csvFile: r.csv_file }
      );
      return;
    }

    // ranking or top_week
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Kỳ hoàn thành</div><div class="kpi-val">${esc(r.from_date)} - ${esc(r.to_date)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Đơn hợp lệ / Số KH</div><div class="kpi-val">${fmtNum(r.total_orders)} / ${fmtNum(r.total_customers)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Sản lượng (Kg / m³)</div><div class="kpi-val">${fmtNum(r.total_weight_kg)} / ${fmtNum(r.total_volume_m3)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng Phí DV VIP</div><div class="kpi-val green-text">${fmtNum(r.total_fee_vnd)} đ</div></div>
      </div>`;

    let awardsHtml = "";
    if ((r.awards || []).length) {
      const awRows = r.awards
        .map(
          (a) => `
        <tr>
          <td><span class="badge badge-read">${esc(a.gift)}</span></td>
          <td><strong>${esc(a.customer_code)}</strong></td>
          <td>${esc(a.masked_name || "-")}</td>
          <td>${esc(a.vip)}</td>
          <td class="num">${fmtNum(a.orders)}</td>
          <td class="num">${fmtNum(a.weight_kg)}</td>
          <td class="num">${esc(a.volume_m3)}</td>
          <td class="num"><strong>${fmtNum(a.fee_vnd)}</strong></td>
        </tr>`
        )
        .join("");
      awardsHtml = `
        <h4>Danh sách giải thưởng (${r.awards.length} giải)</h4>
        <div class="table-wrap" style="margin-bottom:14px">
          <table class="data-table"><thead><tr><th>Giải thưởng</th><th>Mã KH</th><th>Tên KH (che)</th><th>VIP</th><th class="num">Đơn</th><th class="num">Kg</th><th class="num">m³</th><th class="num">Phí DV VIP</th></tr></thead><tbody>${awRows}</tbody></table>
        </div>`;
    }

    const lbRows = (r.rows || [])
      .slice(0, 50)
      .map(
        (x) => `
      <tr>
        <td>${x.rank}</td>
        <td><strong>${esc(x.customer_code)}</strong></td>
        <td>${esc(x.masked_name || "-")}</td>
        <td>${esc(x.vip)}</td>
        <td class="num">${fmtNum(x.orders)}</td>
        <td class="num">${fmtNum(x.weight_kg)}</td>
        <td class="num">${esc(x.volume_m3)}</td>
        <td class="num"><strong>${fmtNum(x.fee_vnd)}</strong></td>
        <td>${x.gift ? `<span class="badge badge-dry">${esc(x.gift)}</span>` : ""}</td>
      </tr>`
      )
      .join("");
    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}${awardsHtml}
      <h4>Bảng Xếp Hạng chi tiết (hiển thị tối đa 50/${fmtNum(r.total_customers)} KH — tải CSV để xem đủ)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Tên KH (che)</th><th>VIP</th><th class="num">Tổng đơn</th><th class="num">Kg</th><th class="num">m³</th><th class="num">Phí DV VIP</th><th>Quà Tạm Tính</th></tr></thead><tbody>${lbRows}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  // PHASE 2 RENDERERS (Kinh doanh)
  if (actionId === "quick-quote") {
    state.lastQuoteCopyText = r.copy_text || "";
    const isLcl = r.quote_type === "LCL";
    const kpis = isLcl
      ? `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Tuyến &amp; VIP (${esc(r.win_scheme)})</div><div class="kpi-val">${esc(r.route)} · ${esc(r.vip_level)}</div><div class="muted">${fmtNum(r.kg)} kg · ${r.cbm} m³ (K=${r.k_applied})</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Cước VC TQ-VN (${esc(r.win_unit)})</div><div class="kpi-val">${fmtNum(r.cuoc_vc_vnd)} đ</div><div class="muted">VIP ${fmtNum(r.cost_vip_vnd)} đ vs LH ${fmtNum(r.cost_lh_vnd)} đ</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Ủy thác / Rủi ro / Thuế</div><div class="kpi-val">${fmtNum(r.phi_ut_vnd + r.phi_rr_vnd + r.total_taxes_vnd)} đ</div><div class="muted">UT ${fmtNum(r.phi_ut_vnd)} · RR ${fmtNum(r.phi_rr_vnd)} · Thuế ${fmtNum(r.total_taxes_vnd)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Giá trị xuất HĐ (đã VAT)</div><div class="kpi-val green-text">${fmtNum(r.total_invoice_vnd)} đ</div><div class="muted">Lãi dự kiến: ${fmtNum(r.expected_profit_vnd)} đ (${r.profit_margin_pct}%)</div></div>
      </div>`
      : `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Loại báo giá</div><div class="kpi-val">FCL (${fmtNum(r.item_count)} mục)</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Trị giá hàng hóa</div><div class="kpi-val">${fmtNum(r.total_value_vnd)} đ</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng phí DV + Thuế</div><div class="kpi-val">${fmtNum((r.selling_price_vnd || 0) + (r.total_taxes_vnd || 0))} đ</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Giá trị xuất HĐ (đã VAT)</div><div class="kpi-val green-text">${fmtNum(r.total_invoice_vnd)} đ</div></div>
      </div>`;

    const tblRows = (r.rows || [])
      .map((x) =>
        isLcl
          ? `<tr><td>${x.index}</td><td><strong>${esc(x.name)}</strong></td><td class="num">${fmtNum(x.qty)}</td><td class="num">${fmtNum(x.c1_value_vnd)}</td><td class="num">${fmtNum(x.c2_freight_vnd)}</td><td class="num">${fmtNum(x.c3_trust_vnd)}</td><td class="num">${fmtNum(x.c9_cif_dap_vnd)}</td><td class="num">${fmtNum(x.c13_direct_tax_vnd)}</td><td class="num">${fmtNum(x.c14_vat_vnd)}</td><td class="num"><strong>${fmtNum(x.c16_invoice_vnd)}</strong></td><td class="num">${x.unit_dap_usd} USD</td></tr>`
          : `<tr><td>${x.index}</td><td><strong>${esc(x.name)}</strong></td><td class="num">${fmtNum(x.qty)}</td><td class="num">${fmtNum(x.c1_value_vnd)}</td><td class="num">${fmtNum(x.c7_exw_vnd)}</td><td class="num">${fmtNum(x.c8_cif_vnd)}</td><td class="num">${fmtNum(x.c12_direct_tax_vnd)}</td><td class="num">${fmtNum(x.c13_vat_vnd)}</td><td class="num"><strong>${fmtNum(x.c15_invoice_vnd)}</strong></td><td class="num">${x.unit_exw_usd} USD</td></tr>`
      )
      .join("");
    const thead = isLcl
      ? `<tr><th>#</th><th>Mặt hàng</th><th class="num">SL</th><th class="num">Giá trị hàng</th><th class="num">Cước VC</th><th class="num">Ủy thác</th><th class="num">Giá CIF/DAP</th><th class="num">Thuế NK/Khác</th><th class="num">Thuế VAT</th><th class="num">Xuất HĐ</th><th class="num">Đơn giá DAP</th></tr>`
      : `<tr><th>#</th><th>Mặt hàng</th><th class="num">SL</th><th class="num">Giá trị hàng</th><th class="num">Giá EXW</th><th class="num">Giá CIF</th><th class="num">Thuế NK/Khác</th><th class="num">Thuế VAT</th><th class="num">Xuất HĐ</th><th class="num">Đơn giá EXW</th></tr>`;

    const cashflowHtml = isLcl
      ? `<p class="muted" style="margin:6px 0"><strong>Dòng tiền 3 bước:</strong> Thanh toán NCC (Khoản 1): <strong>${fmtNum(r.payment_1_supplier_vnd)} đ</strong> · Thanh toán Hóa đơn hàng về (Khoản 2): <strong>${fmtNum(r.payment_2_invoice_vnd)} đ</strong> · Cấn trừ cước còn lại (Khoản 3): <strong>${fmtNum(r.balance_payment_3_vnd)} đ</strong></p>`
      : "";

    const bodyHtml = `
      ${kpis}${cashflowHtml}
      <div class="table-wrap max-h"><table class="data-table"><thead>${thead}</thead><tbody>${tblRows}</tbody></table></div>
      <div class="kd-toolbar-row" style="margin-top:12px">
        <h4 style="margin:0">Văn bản báo giá gửi khách</h4>
        <button class="btn btn-ghost btn-sm" type="button" onclick="copyQuickQuoteText()">Copy báo giá</button>
      </div>
      <div class="copy-quote-box">${esc(r.copy_text || "")}</div>`;
    showResultPanel(job.title, r.summary || job.summary, bodyHtml, { summaryText: r.copy_text || r.summary, csvFile: r.csv_file });
    return;
  }

  if (actionId === "outlook-leads") {
    state.lastOutlookData = r;
    state.lastOutlookJob = job;
    const counts = r.category_counts || {};
    const firstNonEmpty = Object.keys(counts).find((k) => Number(counts[k] || 0) > 0) || "";
    if (!state.outlookExpandedCat || (counts[state.outlookExpandedCat] === undefined && state.outlookExpandedCat !== "ALL")) {
      state.outlookExpandedCat = firstNonEmpty || "ALL";
    }
    renderOutlookResultView();
    return;
  }

  if (actionId === "xnk-lookup") {
    if (r.mode === "notebooklm") {
      const kpis = `
        <div class="kpi-row">
          <div class="kpi-box"><div class="kpi-lbl">Sổ tay NotebookLM</div><div class="kpi-val" style="font-size:15px">${esc(r.notebook_title)}</div></div>
          <div class="kpi-box"><div class="kpi-lbl">Số trích dẫn</div><div class="kpi-val">${fmtNum(r.citations_count || 0)}</div></div>
        </div>`;
      const ansHtml = `<div class="report-scroll" style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:14px">${renderMarkdown(r.answer || "")}</div>`;
      showResultPanel(job.title, r.question || job.summary, `${kpis}${ansHtml}`, { summaryText: `${r.summary}\n${(r.answer || "").slice(0, 600)}` });
      return;
    }

    const c = r.counts || {};
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Biểu thuế VN 2026</div><div class="kpi-val">${fmtNum(c.vn_tariffs || 0)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Rủi ro QCVN / TCVN</div><div class="kpi-val ${c.risk_items > 0 ? "amber-text" : ""}">${fmtNum(c.risk_items || 0)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Hoàn thuế TQ</div><div class="kpi-val">${fmtNum(c.cn_refund || 0)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Lưỡng dụng / GP XK TQ</div><div class="kpi-val ${c.cn_control > 0 ? "red-text" : ""}">${fmtNum(c.cn_control || 0)}</div></div>
      </div>`;

    const tariffRows = (r.vn_tariffs || [])
      .map((t) => `<tr><td><code>${esc(t.code_fmt)}</code></td><td>${esc(t.desc_vi)}<br/><span class="muted">${esc(t.desc_en)}</span></td><td>${esc(t.unit)}</td><td class="num">${esc(t.mfn)}</td><td class="num">${esc(t.vat)}</td><td class="num"><strong>${esc(t.acfta)}</strong></td><td>${esc(t.policy)}</td></tr>`)
      .join("");
    const riskRows = (r.risk_items || [])
      .map((x) => `<tr><td><code>${esc(x.hs_code)}</code></td><td>${esc(x.name)}</td><td><strong>${esc(x.qcvn)}</strong></td><td>${esc(x.requirement)}</td></tr>`)
      .join("");
    const cnRefRows = (r.cn_refund || [])
      .map((x) => `<tr><td><code>${esc(x.hs_cn)}</code></td><td>${esc(x.name_zh)}</td><td class="num">${esc(x.vat)}</td><td class="num"><strong>${esc(x.refund)}</strong></td></tr>`)
      .join("");
    const cnCtrlRows = [
      ...(r.cn_dual_use || []).map((x) => `<tr><td><code>${esc(x.hs_cn)}</code></td><td>${esc(x.source)}</td><td><strong>${esc(x.control_code)}</strong></td><td>${esc(x.detail)}</td></tr>`),
      ...(r.cn_license || []).map((x) => `<tr><td><code>${esc(x.hs_cn)}</code></td><td>Giấy phép XK 2026</td><td>${esc(x.type)}</td><td>${esc(x.name)}</td></tr>`),
    ].join("");
    const annRows = (r.announcements || [])
      .map((a) => `<tr><td><code>${esc(a.code_fmt)}</code></td><td>${esc(a.desc)}</td></tr>`)
      .join("");

    const sections = [
      kpis,
      tariffRows ? `<h4>Biểu thuế XNK Việt Nam 2026</h4><div class="table-wrap max-h" style="margin-bottom:14px"><table class="data-table"><thead><tr><th>Mã HS</th><th>Mô tả hàng hóa</th><th>ĐVT</th><th class="num">MFN</th><th class="num">VAT</th><th class="num">Form E</th><th>Chính sách quản lý</th></tr></thead><tbody>${tariffRows}</tbody></table></div>` : "",
      riskRows ? `<h4>Danh mục hàng hóa rủi ro / Kiểm tra chuyên ngành (QCVN / TCVN)</h4><div class="table-wrap max-h" style="margin-bottom:14px"><table class="data-table"><thead><tr><th>Mã HS</th><th>Tên hàng hóa</th><th>QCVN / TCVN</th><th>Yêu cầu quản lý</th></tr></thead><tbody>${riskRows}</tbody></table></div>` : "",
      cnCtrlRows ? `<h4>Kiểm soát Xuất khẩu Trung Quốc 2026 (Lưỡng dụng / Giấy phép)</h4><div class="table-wrap max-h" style="margin-bottom:14px"><table class="data-table"><thead><tr><th>Mã HS TQ</th><th>Danh mục</th><th>Mã kiểm soát / Loại</th><th>Chi tiết</th></tr></thead><tbody>${cnCtrlRows}</tbody></table></div>` : "",
      cnRefRows ? `<h4>Hoàn thuế Xuất khẩu Trung Quốc</h4><div class="table-wrap max-h" style="margin-bottom:14px"><table class="data-table"><thead><tr><th>Mã HS TQ</th><th>Tên tiếng Trung</th><th class="num">VAT XK</th><th class="num">Tỷ lệ hoàn thuế</th></tr></thead><tbody>${cnRefRows}</tbody></table></div>` : "",
      annRows ? `<h4>Thông báo phân loại Hải quan liên quan</h4><div class="table-wrap max-h"><table class="data-table"><thead><tr><th>Mã HS</th><th>Mô tả thực tế</th></tr></thead><tbody>${annRows}</tbody></table></div>` : "",
    ].join("");

    showResultPanel(job.title, r.summary || job.summary, sections || "<p class='muted'>Không tìm thấy dữ liệu khớp với từ khóa hoặc mã HS này.</p>", {
      summaryText: r.summary || job.summary,
      csvFile: r.csv_file,
    });
    return;
  }

  if (actionId === "pre-doc-check") {
    state.lastPreDocData = r;
    state.lastPreDocJob = job;
    renderPreDocResultView();
    return;
  }

  // CHẶNG 3 RENDERERS (Marketing & Phễu Lead)
  if (actionId === "marketing-channels") {
    const ml = r.meta_live || {};
    const yl = r.yt_live || {};
    const tl = r.tt_live || {};
    const fbLiveVal = ml.ok
      ? `${fmtNum(ml.followers)} followers`
      : "Lỗi / Chưa kết nối";
    const fbLiveSub = ml.ok
      ? `${ml.avg_views !== null && ml.avg_views !== undefined ? `View TB: ${fmtNum(ml.avg_views)}/bài (${ml.posts_count} bài) · ` : ""}${fmtNum(ml.engagements)} tương tác`
      : esc(ml.error || "Kiểm tra META_ACCESS_TOKEN");
    const ytVal = yl.avg_views !== null && yl.avg_views !== undefined ? `${fmtNum(yl.avg_views)} view/clip` : "Chưa có";
    const ttVal = tl.avg_views !== null && tl.avg_views !== undefined ? `${fmtNum(tl.avg_views)} view/clip` : (tl.ads_api_live ? "Ads API Live" : "Chưa có");
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Facebook (Meta Graph API Live)</div><div class="kpi-val">${fbLiveVal}</div><div class="muted">${fbLiveSub}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">YouTube (${esc(yl.source_label || "Live")})</div><div class="kpi-val">${ytVal}</div><div class="muted">${yl.video_count ? `${yl.video_count} clip · Tổng ${fmtNum(yl.total_views)} view` : esc(yl.api_note || "Kênh YouTube Eureka")}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">TikTok (${esc(tl.source_label || "TikTok")})</div><div class="kpi-val">${ttVal}</div><div class="muted">${tl.video_count ? `${tl.video_count} clip · Tổng ${fmtNum(tl.total_views)} view` : ""}${tl.ads_api_live ? ` · Ads API: Live` : ""}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Phễu CMS (T${esc(r.month)}/${esc(r.year)}) &amp; Zalo</div><div class="kpi-val green-text">${fmtNum(r.total_l1 || 0)} / ${fmtNum(r.total_l0 || 0)} L0 (${r.overall_conv_pct || 0}%)</div><div class="muted">Zalo CMS: ${fmtNum(r.zalo_cms_total || 0)} · L2: ${fmtNum(r.total_l2 || 0)}</div></div>
      </div>`;

    const chRows = (r.channels || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.channel)}</strong></td>
        <td><span class="badge ${x.data_source.includes("Live") ? "badge-read" : "badge-dry"}">${esc(x.data_source)}</span></td>
        <td class="num"><strong>${fmtNum(x.l0_count)}</strong></td>
        <td class="num"><strong>${fmtNum(x.l1_count)}</strong></td>
        <td class="num">${x.conv_rate_pct}%</td>
        <td class="num">${fmtNum(x.l2_count)}</td>
        <td class="num">${x.avg_days_to_l1 !== null && x.avg_days_to_l1 !== undefined ? `${x.avg_days_to_l1} ngày` : "-"}</td>
        <td>${esc(x.platform_summary)}</td>
      </tr>`
      )
      .join("");

    const kpiRows = (r.excel_kpis || [])
      .map(
        (x) => `
      <tr>
        <td>${esc(x.source)}</td>
        <td><strong>${esc(x.metric)}</strong></td>
        <td class="num">${esc(x.target)}</td>
        <td class="num"><strong>${esc(x.actual)}</strong></td>
      </tr>`
      )
      .join("");

    const cmsSnapHtml = (r.cms_status_snapshot || []).length
      ? `<p class="muted" style="margin:4px 0 12px"><strong>Toàn cảnh Phễu CMS hiện tại:</strong> ${(r.cms_status_snapshot || [])
          .map((s) => `${esc(s.Text)}: <strong>${fmtNum(s.Count)}</strong>`)
          .join(" · ")}</p>`
      : "";

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}${cmsSnapHtml}
      <h4>So sánh Hiệu quả từng Kênh (Tháng ${esc(r.month)}/${esc(r.year)})</h4>
      <div class="table-wrap max-h" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Kênh</th><th>Nguồn kết nối</th><th class="num">L0 CMS</th><th class="num">Chốt L1</th><th class="num">% Chốt</th><th class="num">Đơn L2</th><th class="num">TB chốt</th><th>Chỉ số nền tảng (Meta / CMS / Excel)</th></tr></thead><tbody>${chRows || "<tr><td colspan='8' class='muted'>Chưa có dữ liệu kênh trong tháng này.</td></tr>"}</tbody></table>
      </div>
      ${kpiRows ? `<h4>Chỉ số Mục tiêu &amp; Thực đạt từ Báo cáo Excel Marketing 2026 (T${esc(r.month)})</h4><div class="table-wrap max-h"><table class="data-table"><thead><tr><th>Báo cáo nguồn</th><th>Hạng mục chỉ số</th><th class="num">Kế hoạch / Target</th><th class="num">Thực tế đạt được</th></tr></thead><tbody>${kpiRows}</tbody></table></div>` : ""}`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "marketing-funnel") {
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Tổng Contact L0 (RAW)</div><div class="kpi-val">${fmtNum(r.total_l0 || 0)}</div><div class="muted">Chưa phân Sale: ${fmtNum(r.unassigned_l0 || 0)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Đã chuyển chính thức (L1)</div><div class="kpi-val green-text">${fmtNum(r.total_l1 || 0)} (${r.conv_l0_l1_pct || 0}%)</div><div class="muted">${esc(r.from_date)} - ${esc(r.to_date)}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Thời gian chốt L0 -&gt; L1</div><div class="kpi-val">${r.avg_days_to_l1 !== null && r.avg_days_to_l1 !== undefined ? `${r.avg_days_to_l1} ngày` : "-"}</div><div class="muted">Trung vị: ${r.median_days_to_l1 !== null && r.median_days_to_l1 !== undefined ? `${r.median_days_to_l1} ngày` : "-"}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Đã phát sinh đơn (L2)</div><div class="kpi-val">${fmtNum(r.total_l2 || 0)} (${r.conv_l0_l2_pct || 0}%)</div><div class="muted">Tỷ lệ L0 thành khách đi hàng</div></div>
      </div>`;

    const chRows = (r.by_channel || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.channel)}</strong></td>
        <td class="num">${fmtNum(x.l0)}</td>
        <td class="num"><strong>${fmtNum(x.l1)}</strong></td>
        <td class="num">${x.conv_pct}%</td>
        <td class="num">${fmtNum(x.l2)}</td>
        <td class="num">${x.avg_days !== null && x.avg_days !== undefined ? `${x.avg_days} ngày` : "-"}</td>
      </tr>`
      )
      .join("");

    const cRows = (r.contacts || [])
      .map(
        (c, idx) => `
      <tr>
        <td>${idx + 1}</td>
        <td><strong>${esc(c.customer_code || "-")}</strong></td>
        <td><strong>${esc(c.full_name)}</strong><br/><span class="muted">${esc(c.phone)}</span></td>
        <td>${esc(c.channel)}<br/><span class="muted">${esc(c.source_name)}</span></td>
        <td>${esc(c.sale_name)}<br/><span class="badge badge-dry" style="font-size:10px">${esc(c.sale_pkd || "-")}</span></td>
        <td>${esc(c.l0_date)}</td>
        <td>${esc(c.l1_date)}</td>
        <td class="num">${c.days_to_l1 !== null && c.days_to_l1 !== undefined ? `<strong>${c.days_to_l1}d</strong> <span class="muted">(${c.hours_to_l1}h)</span>` : "-"}</td>
        <td><span class="badge ${c.is_l1 ? "badge-read" : "badge-dry"}">${esc(c.cms_status_label)}</span></td>
      </tr>`
      )
      .join("");

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}
      <h4>Phân bổ Phễu L0 -&gt; L1 theo Kênh / Nguồn</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Kênh / Nguồn</th><th class="num">Contact L0</th><th class="num">Chốt L1</th><th class="num">% Chốt L0-&gt;L1</th><th class="num">Có đơn L2</th><th class="num">TB ngày chốt</th></tr></thead><tbody>${chRows || "<tr><td colspan='6' class='muted'>Không có dữ liệu.</td></tr>"}</tbody></table>
      </div>
      <h4>Danh sách Contact L0 -&gt; L1 chi tiết (hiển thị tối đa ${fmtNum(r.contacts_shown || 0)}/${fmtNum(r.total_l0 || 0)} — tải CSV để xem đủ)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Khách hàng / SĐT</th><th>Kênh / Nguồn</th><th>Sale phụ trách</th><th>Ngày tạo L0</th><th>Ngày lên L1</th><th class="num">Thời gian chốt</th><th>Trạng thái</th></tr></thead><tbody>${cRows || "<tr><td colspan='9' class='muted'>Không có contact phù hợp bộ lọc.</td></tr>"}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "marketing-sale-ranking") {
    const b = r.best_sale || {};
    const f = r.fastest_sale || {};
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Top 1 Sale chốt từ L0 tốt nhất</div><div class="kpi-val green-text">${esc(b.sale_name || "Chưa có")}</div><div class="muted">${b.sale_name ? `${b.conv_l0_l1_pct}% (${b.l1_count}/${b.l0_count} L0 · TB ${b.avg_days_to_l1 ?? "-"}d)` : "Chưa có L1 trong kỳ"}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Sale xử lý L0 -&gt; L1 nhanh nhất</div><div class="kpi-val">${esc(f.sale_name || "-")}</div><div class="muted">${f.sale_name ? `Trung bình ${f.avg_days_to_l1} ngày (${f.l1_count} L1)` : "-"}</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng đội ngũ Sale (L0 -&gt; L1)</div><div class="kpi-val">${fmtNum(r.total_l1 || 0)} / ${fmtNum(r.total_l0 || 0)}</div><div class="muted">Tỷ lệ chung: ${r.overall_conv_pct || 0}%</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Thời gian chốt TB toàn đội</div><div class="kpi-val">${r.overall_avg_days !== null && r.overall_avg_days !== undefined ? `${r.overall_avg_days} ngày` : "-"}</div><div class="muted">Từ ngày tạo L0 tới Chuyển TK chính thức</div></div>
      </div>`;

    const rkRows = (r.rows || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${x.rank === 1 ? "Top 1" : esc(x.rank)}</strong></td>
        <td><strong>${esc(x.sale_name)}</strong></td>
        <td><span class="badge badge-dry">${esc(x.sale_pkd || "-")}</span></td>
        <td class="num">${fmtNum(x.l0_count)}</td>
        <td class="num"><strong>${fmtNum(x.l1_count)}</strong></td>
        <td class="num"><span class="badge ${x.conv_l0_l1_pct >= 20 ? "badge-read" : x.conv_l0_l1_pct > 0 ? "badge-dry" : ""}">${x.conv_l0_l1_pct}%</span></td>
        <td class="num">${x.avg_days_to_l1 !== null && x.avg_days_to_l1 !== undefined ? `${x.avg_days_to_l1} ngày` : "-"}</td>
        <td class="num">${fmtNum(x.l2_count)} (${x.conv_l0_l2_pct}%)</td>
        <td class="num">${fmtNum(x.sum_orders)}</td>
        <td>${esc(x.top_channel)}</td>
        <td><code>${esc(x.l1_codes || "-")}</code></td>
      </tr>`
      )
      .join("");

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}
      <h4>Bảng xếp hạng Sale chốt từ Contact L0 (${esc(r.from_date)} - ${esc(r.to_date)})</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>Hạng</th><th>Nhân viên Sale</th><th>PKD</th><th class="num">L0 nhận</th><th class="num">Chốt L1</th><th class="num">% Chốt L0-&gt;L1</th><th class="num">TB ngày chốt</th><th class="num">Lên đơn L2</th><th class="num">Tổng đơn</th><th>Nguồn chính</th><th>Mã KH L1</th></tr></thead><tbody>${rkRows || "<tr><td colspan='11' class='muted'>Không có dữ liệu Sale trong kỳ.</td></tr>"}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "marketing-p3") {
    const staff = r.staff_summary || [];
    const biz = r.cms_biz || {};
    const fb = r.fb_live || {};
    const yt = r.yt_live || {};
    const tt = r.tt_live || {};
    const kpiHtml = `
      <div class="kpi-row">
        <div class="kpi-box">
          <div class="kpi-lbl">Doanh số (= Lợi nhuận) Cty / MKT (T${esc(r.month)}/${esc(r.year)})</div>
          <div class="kpi-val">${fmtNum(biz.company_revenue_vnd || 0)} đ</div>
          <div class="muted">LN từ MKT: <strong>${fmtNum(biz.mkt_revenue_vnd || 0)} đ</strong> (${fmtNum(biz.mkt_orders || 0)}/${fmtNum(biz.company_orders || 0)} đơn)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">KH mới (Cty / MKT) &amp; Lợi nhuận KH mới</div>
          <div class="kpi-val">${fmtNum(biz.mkt_new_cust_first_order || 0)} KH MKT · ${fmtNum(biz.company_new_cust_db || 0)} Cty</div>
          <div class="muted">LN mới MKT: <strong>${fmtNum(biz.mkt_new_cust_rev_vnd || 0)} đ</strong> · Cty: ${fmtNum(biz.company_new_cust_rev_vnd || 0)} đ</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Phễu L0 -&gt; L1 &amp; Tỷ lệ giữ chân KH</div>
          <div class="kpi-val">${fmtNum(biz.l1_count || 0)}/${fmtNum(biz.l0_count || 0)} L0 (${biz.l0_l1_pct || 0}%)</div>
          <div class="muted">Giữ chân MKT: <strong>${biz.mkt_retention_pct !== null && biz.mkt_retention_pct !== undefined ? `${biz.mkt_retention_pct}%` : "-"}</strong> · Cty: ${biz.company_retention_pct !== null && biz.company_retention_pct !== undefined ? `${biz.company_retention_pct}%` : "-"}</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">View TB 3 nền tảng (FB / YT / TikTok)</div>
          <div class="kpi-val" style="font-size:15px">${fb.avg_views !== null && fb.avg_views !== undefined ? fmtNum(fb.avg_views) : "-"} / ${yt.avg_views !== null && yt.avg_views !== undefined ? fmtNum(yt.avg_views) : "-"} / ${tt.avg_views !== null && tt.avg_views !== undefined ? fmtNum(tt.avg_views) : "-"}</div>
          <div class="muted">Chuẩn: FB &ge;700 · YT &ge;1.000 · TikTok &ge;2.000</div>
        </div>
      </div>`;

    const metricRows = (r.live_metrics || [])
      .map((m) => {
        const cls =
          m.status === "Đạt" || m.status === "Vượt >150%"
            ? "badge-read"
            : m.status === "Chưa đạt"
            ? "badge-write"
            : "badge-dry";
        return `
      <tr>
        <td><strong>${esc(m.metric)}</strong></td>
        <td><span class="muted">${esc(m.source)}</span></td>
        <td class="num"><strong>${esc(m.actual_display)}</strong></td>
        <td class="num">${esc(m.target_display)}</td>
        <td><span class="badge ${cls}">${esc(m.status)}</span></td>
        <td><span class="muted">${esc(m.note)}</span></td>
      </tr>`;
      })
      .join("");

    const sumRows = staff
      .map(
        (s) => `
      <tr>
        <td><strong>${esc(s.name)}</strong><br/><span class="muted">${esc(s.role)}</span></td>
        <td><code>${esc(s.sheet_used)}</code></td>
        <td class="num red-text">${s.auto_deduct}</td>
        <td class="num green-text">+${s.auto_bonus}</td>
        <td class="num"><strong>${s.auto_score} điểm</strong></td>
        <td><span class="badge ${s.auto_score >= 90 ? "badge-read" : s.auto_score >= 80 ? "badge-dry" : "badge-write"}">${esc(s.auto_grade)} (${s.auto_kpi_pct}% KPI)</span></td>
        <td class="num">${s.is_excel_scored ? `<strong>${s.excel_score}</strong> (${esc(s.excel_grade)})` : `<span class="muted">Chưa chấm</span>`}</td>
      </tr>`
      )
      .join("");

    const detailBlocks = staff
      .map((s) => {
        const aRows = (s.auto_items || [])
          .map((it) => {
            const cls = it.pts < 0 ? "red-text" : it.pts > 0 ? "green-text" : "muted";
            const bdg = it.pts < 0 ? "badge-write" : it.pts > 0 ? "badge-read" : "badge-dry";
            return `
          <tr>
            <td>${esc(it.rule)}</td>
            <td class="num">${esc(it.actual)}</td>
            <td class="num">${esc(it.target)}</td>
            <td class="num ${cls}"><strong>${it.pts > 0 ? `+${it.pts}` : it.pts}</strong></td>
            <td><span class="badge ${bdg}">${esc(it.status)}</span></td>
          </tr>`;
          })
          .join("");
        return `
          <h4>Bảng chấm tự động từ dữ liệu thật — ${esc(s.name)} (${s.auto_score} điểm · ${esc(s.auto_grade)})</h4>
          <div class="table-wrap" style="margin-bottom:12px">
            <table class="data-table"><thead><tr><th>Tiêu chí định lượng (CMS / Social)</th><th class="num">Thực tế</th><th class="num">Chuẩn / Target</th><th class="num">Điểm</th><th>Trạng thái</th></tr></thead><tbody>${aRows}</tbody></table>
          </div>`;
      })
      .join("");

    const matrixRows = (r.monthly_matrix || [])
      .map((row) => {
        const tds = [6, 7, 8, 9, 10, 11, 12]
          .map((m) => {
            const md = row.months?.[String(m)];
            if (!md) return `<td class="num muted">-</td>`;
            if (!md.is_scored) return `<td class="num muted" title="Chưa chấm trên Excel">(${md.score})</td>`;
            const cls = md.score >= 90 ? "green-text" : md.score >= 80 ? "" : "red-text";
            return `<td class="num ${cls}"><strong>${md.score}</strong><br/><span class="muted">${esc(md.grade)}</span></td>`;
          })
          .join("");
        return `<tr><td><strong>${esc(row.name)}</strong><br/><span class="muted">${esc(row.role)}</span></td>${tds}</tr>`;
      })
      .join("");

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpiHtml}
      <h4>Chỉ số thực tế trích xuất từ CMS &amp; Mạng xã hội (Tháng ${esc(r.month)}/${esc(r.year)})</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Chỉ số</th><th>Nguồn</th><th class="num">Thực tế</th><th class="num">Mục tiêu tháng</th><th>Đánh giá</th><th>Ghi chú chi tiết</th></tr></thead><tbody>${metricRows}</tbody></table>
      </div>
      <h4>Bảng điểm P3 Thực tế (Tự động chấm từ CMS + Social) vs Excel chấm tay</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Nhân sự</th><th>Sheet P3</th><th class="num">Trừ tự động</th><th class="num">Cộng tự động</th><th class="num">Điểm P3 Tự động</th><th>Xếp loại Tự động</th><th class="num">Excel chấm tay</th></tr></thead><tbody>${sumRows}</tbody></table>
      </div>
      <p class="muted" style="margin:-4px 0 12px">Lưu ý: Các tiêu chí định tính (đi muộn, vắng họp, thái độ, nộp kịch bản/deadline file) không có trên CMS nên điểm tự động chỉ tính trên phần chỉ số thực tế CMS &amp; Social từ mốc 100 điểm.</p>
      ${detailBlocks}
      <h4>Xu hướng điểm Excel theo tháng (T6 - T12 / 2026 — số trong ngoặc là tháng chưa chấm tay trên Excel)</h4>
      <div class="table-wrap">
        <table class="data-table"><thead><tr><th>Nhân sự</th><th class="num">T6</th><th class="num">T7</th><th class="num">T8</th><th class="num">T9</th><th class="num">T10</th><th class="num">T11</th><th class="num">T12</th></tr></thead><tbody>${matrixRows}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "quantri-p3-pkd") {
    const ov = r.overview || {};
    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box">
          <div class="kpi-lbl">Lợi nhuận (Doanh số) [${esc(ov.pkd || r.pkd_filter || "ALL")}]</div>
          <div class="kpi-val">${fmtNum(ov.profit_vnd || 0)} đ</div>
          <div class="muted">KH tháng (v22/12): <strong>${fmtNum(ov.plan_month_vnd || 0)} đ</strong> (${ov.plan_kpi_pct || 0}%)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Đơn hàng &amp; Khách hàng Active</div>
          <div class="kpi-val">${fmtNum(ov.orders || 0)} đơn · ${fmtNum(ov.active_custs || 0)} KH</div>
          <div class="muted">KH mới (-1): <strong>${fmtNum(ov.new_cust_cnt || 0)} KH</strong> (${fmtNum(ov.new_cust_profit_vnd || 0)} đ LN)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Tỷ lệ Giữ chân &amp; Phễu L0 -&gt; L1</div>
          <div class="kpi-val">${ov.retention_pct !== null && ov.retention_pct !== undefined ? `${ov.retention_pct}%` : "-"} · ${ov.l0_l1_pct || 0}%</div>
          <div class="muted">Nguồn: CustomerCareReport CMS · Lead L0-&gt;L1: <strong>${fmtNum(ov.l1_count || 0)}/${fmtNum(ov.l0_count || 0)}</strong> (Chuẩn: GC &gt;75%, L0-&gt;L1 &ge;5%)</div>
        </div>
        <div class="kpi-box">
          <div class="kpi-lbl">Nhân sự đạt &ge;40tr Lợi nhuận</div>
          <div class="kpi-val green-text">${fmtNum(ov.sales_over_40m_cnt || 0)} / ${fmtNum(ov.active_sales_cnt || 0)} NV</div>
          <div class="muted">Tỷ lệ đạt chuẩn 40tr: <strong>${ov.sales_over_40m_pct || 0}%</strong> (Chuẩn QL: &ge;80%)</div>
        </div>
      </div>`;

    const pkdRows = (r.pkd_summary || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.pkd)}</strong></td>
        <td class="num"><strong>${fmtNum(x.profit_vnd)} đ</strong></td>
        <td class="num">${fmtNum(x.plan_month_vnd)} đ</td>
        <td class="num"><span class="badge ${x.plan_kpi_pct >= 90 ? "badge-read" : "badge-write"}">${x.plan_kpi_pct}%</span></td>
        <td class="num">${fmtNum(x.vip_rev_vnd)} đ</td>
        <td class="num">${fmtNum(x.orders)} / ${fmtNum(x.active_custs)}</td>
        <td class="num">${fmtNum(x.new_cust_cnt)} (${fmtNum(x.new_cust_profit_vnd)} đ)</td>
        <td class="num">${x.retention_pct !== null && x.retention_pct !== undefined ? `${x.retention_pct}%` : "-"}</td>
        <td class="num">${x.l1_count}/${x.l0_count} (${x.l0_l1_pct}%)</td>
        <td class="num">${x.sales_over_40m_cnt}/${x.active_sales_cnt} (${x.sales_over_40m_pct}%)</td>
      </tr>`
      )
      .join("");

    const mgmtRows = (r.mgmt_cards || [])
      .map(
        (m) => `
      <tr>
        <td><strong>${esc(m.role)}</strong></td>
        <td><span class="badge badge-dry">${esc(m.scope)}</span></td>
        <td class="num"><strong>${fmtNum(m.profit_vnd)} đ</strong></td>
        <td class="num"><span class="badge ${m.plan_kpi_pct >= 90 ? "badge-read" : "badge-write"}">${m.plan_kpi_pct}%</span></td>
        <td class="num">${m.retention_pct !== null && m.retention_pct !== undefined ? `${m.retention_pct}%` : "-"}</td>
        <td class="num">${m.l0_l1_pct}%</td>
        <td class="num">${esc(m.sales_over_40m_txt)}</td>
        <td class="num"><span class="badge ${m.auto_score >= 90 ? "badge-read" : m.auto_score >= 75 ? "badge-dry" : "badge-write"}"><strong>${m.auto_score} điểm</strong></span></td>
        <td class="num">${m.excel_scored ? `<strong>${m.excel_score} điểm</strong>` : `<span class="muted">Chưa chấm</span>`}</td>
      </tr>`
      )
      .join("");

    const criteriaHtml = (r.mgmt_cards || [])
      .filter((m) => (m.criteria || []).length > 0)
      .map((m) => {
        const rows = m.criteria
          .map(
            (c) => `
          <tr>
            <td>${esc(c.criteria)}</td>
            <td class="num">${c.weight_pct}%</td>
            <td class="num">${esc(c.actual)}</td>
            <td class="num"><strong>${c.earned_pct}%</strong></td>
            <td><span class="badge ${c.status.includes("Chưa") ? "badge-write" : "badge-read"}">${esc(c.status)}</span></td>
          </tr>`
          )
          .join("");
        return `
          <h4>Chi tiết chấm P3 tự động — ${esc(m.role)} (${esc(m.scope)} · ${m.auto_score} điểm)</h4>
          <div class="table-wrap" style="margin-bottom:12px">
            <table class="data-table"><thead><tr><th>Tiêu chí Quản lý (File Đánh giá P3_ BP Quản lý.xlsx)</th><th class="num">Trọng số</th><th class="num">Thực tế CMS</th><th class="num">Điểm quy đổi</th><th>Trạng thái</th></tr></thead><tbody>${rows}</tbody></table>
          </div>`;
      })
      .join("");

    const saleRows = (r.sales_rows || [])
      .map(
        (s) => `
      <tr>
        <td><strong>${s.rank}</strong></td>
        <td><strong>${esc(s.sale_name)}</strong></td>
        <td><span class="badge badge-dry">${esc(s.pkd)}</span></td>
        <td class="num"><strong>${fmtNum(s.profit_vnd)} đ</strong></td>
        <td class="num">${fmtNum(s.vip_rev_vnd)} đ</td>
        <td class="num">${fmtNum(s.orders)}</td>
        <td class="num">${fmtNum(s.active_custs)}</td>
        <td class="num">${fmtNum(s.new_cust_cnt)} (${fmtNum(s.new_cust_profit_vnd)} đ)</td>
        <td class="num">${s.retention_pct !== null && s.retention_pct !== undefined ? `${s.retention_pct}%` : "-"}</td>
        <td class="num">${s.l1_count}/${s.l0_count} ${s.l0_l1_pct !== null && s.l0_l1_pct !== undefined ? `(${s.l0_l1_pct}%)` : ""}</td>
        <td><span class="badge ${s.over_40m ? "badge-read" : "badge-dry"}">${s.over_40m ? "Đạt >=40tr" : "<40tr"}</span></td>
      </tr>`
      )
      .join("");

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${kpis}
      <h4>1. Tổng hợp Thực đạt theo Phòng Kinh Doanh vs Kế hoạch v22 (T${esc(r.month)}/${esc(r.year)})</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>PKD</th><th class="num">Lợi nhuận</th><th class="num">KH tháng (v22)</th><th class="num">% KH</th><th class="num">DT VIP (tham khảo)</th><th class="num">Đơn / KH</th><th class="num">KH mới (-1) &amp; LN</th><th class="num">Giữ chân</th><th class="num">L0 -&gt; L1</th><th class="num">NV &ge;40tr</th></tr></thead><tbody>${pkdRows}</tbody></table>
      </div>
      <h4>2. Tổng hợp Đánh giá P3 Quản lý (Tự động CMS vs File HR OneDrive)</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Chức danh</th><th>Phạm vi</th><th class="num">Lợi nhuận</th><th class="num">% KH (&ge;90%)</th><th class="num">Giữ chân (&gt;75%)</th><th class="num">Lead (&ge;5%)</th><th class="num">NV &ge;40tr</th><th class="num">P3 Tự động</th><th class="num">Excel HR</th></tr></thead><tbody>${mgmtRows}</tbody></table>
      </div>
      ${criteriaHtml}
      <h4>3. Bảng KPI &amp; Lợi nhuận từng Nhân viên Kinh doanh (${(r.sales_rows || []).length} Sale)</h4>
      <div class="table-wrap max-h">
        <table class="data-table"><thead><tr><th>#</th><th>Sale NVKD</th><th>PKD</th><th class="num">Lợi nhuận (DS)</th><th class="num">DT VIP</th><th class="num">Đơn</th><th class="num">KH Active</th><th class="num">KH mới (-1) &amp; LN</th><th class="num">Giữ chân</th><th class="num">L0 -&gt; L1</th><th>Mốc 40tr</th></tr></thead><tbody>${saleRows || "<tr><td colspan='11' class='muted'>Không có dữ liệu Sale theo bộ lọc.</td></tr>"}</tbody></table>
      </div>`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  if (actionId === "quantri-report-v22") {
    const sc = r.scope_summary || {};
    const xlsxUrl = r.xlsx_file
      ? apiUrl(withTokenQuery(`/api/downloads/file?name=${encodeURIComponent(r.xlsx_file)}`))
      : "";
    const dlBar = xlsxUrl
      ? `<div style="margin:0 0 12px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">
           <a class="btn btn-primary" href="${xlsxUrl}" download>Tải báo cáo Excel đa sheet (.xlsx chuẩn v22)</a>
           <span class="muted">Bao gồm 5 sheet: B2_Tong_Hop_PKD, Xu_Huong_Thang, Phan_Tang_KH, Top_25_Khach_Hang, Xep_Hang_Sale_YTD</span>
         </div>`
      : "";

    const kpis = `
      <div class="kpi-row">
        <div class="kpi-box"><div class="kpi-lbl">Lợi nhuận YTD [${esc(r.pkd_filter || "ALL")}]</div><div class="kpi-val">${fmtNum(sc.profit_vnd || 0)} đ</div><div class="muted">Từ T01 - T${String(r.to_month || 11).padStart(2, "0")}/${esc(r.year)} (${r.months_loaded || 0} tháng)</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Hoàn thành Kế hoạch Năm 2026 (v22)</div><div class="kpi-val green-text">${sc.ach_2026_pct || 0}%</div><div class="muted">KH Năm: <strong>${fmtNum(sc.plan_2026_vnd || 0)} đ</strong></div></div>
        <div class="kpi-box"><div class="kpi-lbl">DT VIP tham khảo &amp; Biên LN</div><div class="kpi-val">${sc.margin_pct || 0}%</div><div class="muted">DT VIP: ${fmtNum(sc.vip_rev_vnd || 0)} đ</div></div>
        <div class="kpi-box"><div class="kpi-lbl">Tổng Đơn &amp; Khách hàng YTD</div><div class="kpi-val">${fmtNum(sc.orders || 0)} đơn</div><div class="muted">${fmtNum(sc.active_custs || 0)} KH đã phát sinh giao dịch</div></div>
      </div>`;

    const pkdRows = (r.by_pkd || [])
      .map(
        (x) => `
      <tr ${x.pkd === "Tổng công ty" ? 'style="background:#f8fafc;font-weight:700"' : ""}>
        <td><strong>${esc(x.pkd)}</strong></td>
        <td class="num">${fmtNum(x.orders)}</td>
        <td class="num">${fmtNum(x.active_custs)}</td>
        <td class="num">${fmtNum(x.new_cust_cnt)}</td>
        <td class="num"><strong>${fmtNum(x.profit_vnd)} đ</strong></td>
        <td class="num">${fmtNum(x.vip_rev_vnd)} đ</td>
        <td class="num">${x.margin_pct}%</td>
        <td class="num">${fmtNum(x.avg_month_profit_vnd)} đ</td>
        <td class="num">${fmtNum(x.plan_2026_vnd)} đ</td>
        <td class="num"><span class="badge ${x.ach_2026_pct >= 80 ? "badge-read" : "badge-dry"}">${x.ach_2026_pct}%</span></td>
        <td class="num">${fmtNum(x.base_10t_2025_vnd)} đ</td>
      </tr>`
      )
      .join("");

    const mRows = (r.monthly_trend || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.label)}</strong></td>
        <td class="num">${fmtNum(x.orders)}</td>
        <td class="num">${fmtNum(x.active_custs)}</td>
        <td class="num">${fmtNum(x.new_cust_cnt)}</td>
        <td class="num"><strong>${fmtNum(x.profit_vnd)} đ</strong></td>
        <td class="num">${fmtNum(x.vip_rev_vnd)} đ</td>
        <td class="num">${x.margin_pct}%</td>
        <td class="num ${x.mom_pct !== null && x.mom_pct < 0 ? "red-text" : "green-text"}">${x.mom_pct !== null && x.mom_pct !== undefined ? `${x.mom_pct > 0 ? "+" : ""}${x.mom_pct}%` : "-"}</td>
        <td class="num">${fmtNum(x.cum_profit_vnd)} đ</td>
      </tr>`
      )
      .join("");

    const tierRows = (r.customer_tiers || [])
      .map(
        (x) => `
      <tr>
        <td><strong>${esc(x.tier)}</strong></td>
        <td class="num">${fmtNum(x.cust_cnt)}</td>
        <td class="num">${fmtNum(x.orders)}</td>
        <td class="num"><strong>${fmtNum(x.profit_vnd)} đ</strong></td>
        <td class="num">${x.share_pct}%</td>
      </tr>`
      )
      .join("");

    const topCustRows = (r.top_customers || [])
      .map(
        (c) => `
      <tr>
        <td><strong>${c.rank}</strong></td>
        <td><code>${esc(c.ccode)}</code></td>
        <td>${esc(c.sale_name)}</td>
        <td><span class="badge badge-dry">${esc(c.pkd)}</span></td>
        <td class="num">${fmtNum(c.orders)}</td>
        <td class="num"><strong>${fmtNum(c.profit_vnd)} đ</strong></td>
        <td>${esc(c.tier)}</td>
        <td class="num">${c.share_pct}%</td>
      </tr>`
      )
      .join("");

    const ytdSaleRows = (r.sale_ytd_ranking || [])
      .map(
        (s) => `
      <tr>
        <td><strong>${s.rank}</strong></td>
        <td><strong>${esc(s.sale_name)}</strong></td>
        <td><span class="badge badge-dry">${esc(s.pkd)}</span></td>
        <td class="num">${fmtNum(s.orders)}</td>
        <td class="num">${fmtNum(s.active_custs)}</td>
        <td class="num">${fmtNum(s.new_cust_cnt)}</td>
        <td class="num"><strong>${fmtNum(s.profit_vnd)} đ</strong></td>
        <td class="num">${s.share_pct}%</td>
      </tr>`
      )
      .join("");

    const v22List = (r.v22_sheets || [])
      .map((s) => `<code>${esc(s.sheet)}</code>: ${esc(s.title)}`)
      .join(" &nbsp;|&nbsp; ");

    showResultPanel(
      job.title,
      r.summary || job.summary,
      `${dlBar}${kpis}
      <h4>1. Kết quả Kinh doanh theo Phòng (Cấu trúc B2_Ket_Qua_2026)</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>PKD</th><th class="num">Số đơn</th><th class="num">KH Active</th><th class="num">KH mới (-1)</th><th class="num">Lợi nhuận YTD</th><th class="num">DT VIP</th><th class="num">Biên LN</th><th class="num">TB tháng</th><th class="num">KH Năm 2026</th><th class="num">% HT KH</th><th class="num">Nền 10T/25</th></tr></thead><tbody>${pkdRows}</tbody></table>
      </div>
      <h4>2. Xu hướng Lợi nhuận theo Tháng (T01 - T${String(r.to_month || 11).padStart(2, "0")}/${esc(r.year)})</h4>
      <div class="table-wrap" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>Tháng</th><th class="num">Đơn</th><th class="num">KH Active</th><th class="num">KH mới (-1)</th><th class="num">Lợi nhuận</th><th class="num">DT VIP</th><th class="num">Biên LN</th><th class="num">MoM %</th><th class="num">Lũy kế YTD</th></tr></thead><tbody>${mRows}</tbody></table>
      </div>
      <h4>3. Phân tầng Khách hàng YTD &amp; Top 25 Khách hàng đóng góp Lợi nhuận cao nhất</h4>
      <div class="table-wrap" style="margin-bottom:10px">
        <table class="data-table"><thead><tr><th>Phân tầng</th><th class="num">Số KH</th><th class="num">Số đơn</th><th class="num">Tổng Lợi nhuận YTD</th><th class="num">Tỷ trọng</th></tr></thead><tbody>${tierRows}</tbody></table>
      </div>
      <div class="table-wrap max-h" style="margin-bottom:14px">
        <table class="data-table"><thead><tr><th>#</th><th>Mã KH</th><th>Sale phụ trách</th><th>PKD</th><th class="num">Số đơn</th><th class="num">Lợi nhuận YTD</th><th>Phân tầng</th><th class="num">Tỷ trọng</th></tr></thead><tbody>${topCustRows || "<tr><td colspan='8' class='muted'>Chưa có dữ liệu.</td></tr>"}</tbody></table>
      </div>
      <h4>4. Xếp hạng Nhân viên Kinh doanh YTD (${(r.sale_ytd_ranking || []).length} Sale dẫn đầu)</h4>
      <div class="table-wrap max-h" style="margin-bottom:12px">
        <table class="data-table"><thead><tr><th>#</th><th>Sale NVKD</th><th>PKD</th><th class="num">Đơn</th><th class="num">KH Active</th><th class="num">KH mới (-1)</th><th class="num">Lợi nhuận YTD</th><th class="num">Tỷ trọng</th></tr></thead><tbody>${ytdSaleRows || "<tr><td colspan='8' class='muted'>Chưa có dữ liệu.</td></tr>"}</tbody></table>
      </div>
      ${v22List ? `<p class="muted" style="font-size:12px"><strong>Mục lục 18 bảng tham chiếu v22:</strong> ${v22List}</p>` : ""}`,
      { summaryText: r.summary || job.summary, csvFile: r.csv_file }
    );
    return;
  }

  // Interactive Outlook & Pre-Doc helpers below:

  // Fallback for executed CMS write actions (sync-onedrive-done, clean-status9-eta, upgrade-vip-plus1)
  const s = r.summary && typeof r.summary === "object" ? r.summary : r.counts || {};
  const kpiBoxes =
    s && typeof s === "object" && Object.keys(s).length
      ? `<div class="kpi-row">${Object.entries(s)
          .map(([k, v]) => `<div class="kpi-box"><div class="kpi-lbl">${esc(k)}</div><div class="kpi-val">${fmtNum(v)}</div></div>`)
          .join("")}</div>`
      : "";
  showResultPanel(
    job.title,
    typeof r.summary === "string" ? r.summary : job.summary,
    `${kpiBoxes}<pre style="max-height:320px;overflow:auto;background:#f8fafc;padding:10px;border:1px solid #e2e8f0;border-radius:8px;font-size:12px;">${esc(JSON.stringify(r, null, 2).slice(0, 8000))}</pre>`,
    { summaryText: job.summary, csvFile: r.csv_file || "" }
  );
}

/* ---------------- 2-STEP WRITE ACTIONS ---------------- */
async function runWriteDryRun(actionId) {
  let payload = { mode: "dry_run" };
  if (actionId === "sync-onedrive-done") {
    payload.lookback_months = Number(document.getElementById("in-done-months").value || 2);
    payload.send_telegram = document.getElementById("in-done-tg").checked;
  } else if (actionId === "upgrade-vip-plus1") {
    payload.csv_file = document.getElementById("in-vip-csv").value;
    payload.target_month = document.getElementById("in-vip-month").value.trim();
    if (!payload.csv_file || !payload.target_month) {
      return toast("Vui lòng chọn file CSV và nhập Tháng hiệu lực (vd: 01/2027).", "err");
    }
  }

  toast("Đang chạy Dry-Run (chỉ đọc, chưa ghi lên CMS)...");
  try {
    const res = await apiFetch(`/api/actions/${actionId}`, {
      method: "POST",
      body: JSON.stringify(payload),
    });

    state.pendingConfirm = { actionId, confirmToken: res.confirm_token || "" };
    document.getElementById("confirm-write-title").textContent = `Xác nhận 2 bước: ${res.job.title}`;

    if (res.async) {
      const isPy = res.engine === "python" || res.job?.engine === "python";
      if (isPy) {
        document.getElementById("confirm-write-body").innerHTML = `
          <p><strong>Đang chạy Dry-Run bằng Python...</strong> (Job <code>${esc(res.job.job_id)}</code>)</p>
          <p class="muted">Đang quét VIP thực tế và gói đang có trên CMS, danh sách kiểm tra sẽ tự hiện ra sau vài giây...</p>`;
        pollPythonJob(res.job.job_id, actionId, { isWriteDryRun: true });
      } else {
        document.getElementById("confirm-write-body").innerHTML = `
          <p>Đã gửi yêu cầu <strong>Dry-Run</strong> sang Antigravity (Job <code>${esc(res.job.job_id)}</code>).</p>
          <p class="muted">Sau khi kiểm tra file Dry-Run xuất ra trong Kho File Báo Cáo xong, bạn có thể bấm nút <strong>Xác nhận GHI THẬT</strong> bên dưới (hiệu lực 30 phút).</p>`;
      }
    } else {
      document.getElementById("confirm-write-body").innerHTML = buildWriteConfirmHtml(actionId, res.job, res.result || {});
    }

    openModal("modal-confirm-write");
    loadJobs();
  } catch (err) {
    toast("Dry-Run lỗi: " + err.message, "err");
    loadJobs();
  }
}

document.getElementById("btn-confirm-execute").addEventListener("click", async () => {
  if (!state.pendingConfirm) return;
  const { actionId, confirmToken } = state.pendingConfirm;
  try {
    const res = await apiFetch(`/api/actions/${actionId}`, {
      method: "POST",
      body: JSON.stringify({ mode: "execute", confirm_token: confirmToken }),
    });
    state.pendingConfirm = null;
    closeModal("modal-confirm-write");
    if (res.engine === "python" || res.job?.engine === "python") {
      toast(`Đã kích hoạt GHI THẬT bằng Python (Job ${res.job.job_id})`, "ok");
      showResultPanel(
        res.job.title,
        `Đang thực thi GHI CMS bằng Python · Job ID: ${res.job.job_id}`,
        `<p>Đang chạy trực tiếp trên server Python...</p>`
      );
      pollPythonJob(res.job.job_id, actionId, { isExecute: true });
    } else {
      toast(`Đã kích hoạt GHI THẬT (Job ${res.job.job_id})`, "ok");
    }
    loadHealth();
    loadJobs();
  } catch (err) {
    toast("Không thể thực thi: " + err.message, "err");
  }
});

/* ---------------- AUTOMATION CONTROL TOWER ---------------- */
function renderSidecarCardHtml(s) {
  const stBadge =
    s.ui_state === "running"
      ? `<span class="badge badge-running">Đang chạy</span>`
      : s.ui_state === "ok"
      ? `<span class="badge badge-read">Hoàn thành</span>`
      : s.ui_state === "warning"
      ? `<span class="badge badge-dry">Cảnh báo</span>`
      : `<span class="badge">Chờ lịch</span>`;
  return `
    <div class="auto-card state-${esc(s.ui_state)}">
      <div class="auto-card-head">
        <div>
          <div class="auto-title">${esc(stripEmoji(s.display_name))}</div>
          <div class="muted">${esc(stripEmoji(s.group_label))} · <code>${esc(s.id)}</code></div>
        </div>
        ${stBadge}
      </div>
      <div class="auto-meta">
        <span>Lịch: ${esc(s.cron_human || s.cron_raw || "Chưa rõ lịch")}</span>
        <span>Chạy cuối: <strong>${esc(s.latest_time_vn || "Chưa có dữ liệu")}</strong></span>
      </div>
      <div class="auto-preview">${esc(stripEmoji(s.latest_preview || s.description || "Chưa có log kết quả trong DB."))}</div>
      <div class="auto-foot">
        <button class="btn btn-ghost btn-sm" ${s.latest_cid ? "" : "disabled"} onclick="viewConversation('${esc(s.latest_cid)}')">Xem kết quả</button>
        <button class="btn btn-primary btn-sm" onclick="runSidecarNow('${esc(s.id)}')">Chạy ngay</button>
      </div>
    </div>`;
}

function renderWinTasksTableHtml(tasks) {
  if (!tasks.length) return "";
  const rows = tasks
    .map((w) => {
      const badge =
        w.ui_state === "ok"
          ? `<span class="badge badge-read">OK (0)</span>`
          : w.ui_state === "running"
          ? `<span class="badge badge-running">Đang chạy</span>`
          : `<span class="badge badge-write">Lỗi (${esc(w.last_result)})</span>`;
      return `
      <tr>
        <td>${badge}</td>
        <td><strong>${esc(stripEmoji(w.short_name))}</strong><div class="muted">${esc(stripEmoji(w.comment))}</div></td>
        <td>${esc(w.schedule)}</td>
        <td>${esc(w.last_run)}</td>
        <td>${esc(w.next_run)}</td>
        <td><code>${esc(w.last_result)}</code></td>
        <td><button class="btn btn-ghost btn-sm" onclick="runWinTask('${esc(w.task_name)}')">Chạy ngay</button></td>
      </tr>`;
    })
    .join("");
  return `
    <h3 class="subgroup-title">Windows Scheduled Tasks (${tasks.length})</h3>
    <div class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Trạng thái</th>
            <th>Tên Task</th>
            <th>Lịch chạy</th>
            <th>Lần chạy cuối</th>
            <th>Lần chạy kế tiếp</th>
            <th>Mã kết quả</th>
            <th>Thao tác</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
    </div>`;
}

async function loadAutomations() {
  if (!isConnectedMode() && state.previewData) {
    state.automations = state.previewData.automations;
    renderAutomations();
    return;
  }
  try {
    const data = await apiFetch("/api/automations");
    state.automations = data;
    renderAutomations();
  } catch (err) {
    toast("Lỗi tải Automation: " + err.message, "err");
  }
}

function renderAutomations() {
  const sidecars = state.automations.sidecars || [];
  const winTasks = state.automations.windows_tasks || [];
  const sections = ["kinhdoanh", "branding", "marketing", "hethong"];

  for (const sec of sections) {
    const host = document.getElementById(`auto-${sec}`);
    if (!host) continue;
    const secSc = sidecars.filter((s) => (SIDECAR_SECTION[s.id] || "hethong") === sec);
    const secWin = winTasks.filter((w) => (WINTASK_SECTION[w.short_name] || "hethong") === sec);

    let html = "";
    if (sec === "branding") {
      const used = new Set();
      for (const [subName, ids] of Object.entries(BRANDING_SUBGROUP)) {
        const subItems = secSc.filter((s) => ids.includes(s.id));
        subItems.forEach((s) => used.add(s.id));
        if (subItems.length) {
          html += `<h3 class="subgroup-title">${esc(subName)} (${subItems.length})</h3>`;
          html += `<div class="auto-grid">${subItems.map(renderSidecarCardHtml).join("")}</div>`;
        }
      }
      const leftover = secSc.filter((s) => !used.has(s.id));
      if (leftover.length) {
        html += `<h3 class="subgroup-title">Khác (${leftover.length})</h3>`;
        html += `<div class="auto-grid">${leftover.map(renderSidecarCardHtml).join("")}</div>`;
      }
    } else if (secSc.length) {
      html += `<div class="auto-grid">${secSc.map(renderSidecarCardHtml).join("")}</div>`;
    }

    html += renderWinTasksTableHtml(secWin);
    host.innerHTML = html || `<p class="muted">Không có automation nào trong phân khu này.</p>`;
  }

  // Update sidebar warning badges and home overview
  const allSections = ["quantri", "marketing", "kinhdoanh", "branding", "hethong"];
  const homeRows = [];
  for (const sec of allSections) {
    const secSc = sidecars.filter((s) => (SIDECAR_SECTION[s.id] || "hethong") === sec);
    const secWin = winTasks.filter((w) => (WINTASK_SECTION[w.short_name] || "hethong") === sec);
    const warnCount =
      secSc.filter((s) => s.ui_state === "warning" || s.ui_state === "error").length +
      secWin.filter((w) => w.ui_state !== "ok" && w.ui_state !== "running").length;

    const badge = document.getElementById(`badge-${sec}`);
    if (badge) {
      badge.textContent = String(warnCount);
      badge.classList.toggle("hidden", warnCount === 0);
    }

    const totalAuto = secSc.length + secWin.length;
    homeRows.push(`
      <div class="section-summary-card">
        <div class="section-summary-head">
          <strong>${esc(SECTION_LABELS[sec])}</strong>
          ${warnCount > 0 ? `<span class="badge badge-write">${warnCount} cảnh báo</span>` : `<span class="badge badge-read">Ổn định</span>`}
        </div>
        <div class="muted">${secSc.length} Sidecar · ${secWin.length} Windows Task (Tổng: ${totalAuto})</div>
        <button class="btn btn-ghost btn-sm" onclick="showView('${sec}')">Mở phân khu</button>
      </div>`);
  }

  const kpiSc = document.getElementById("kpi-sidecars");
  const kpiWin = document.getElementById("kpi-wintasks");
  const homeList = document.getElementById("home-section-list");
  if (kpiSc) kpiSc.textContent = String(sidecars.length);
  if (kpiWin) kpiWin.textContent = String(winTasks.length);
  if (homeList) homeList.innerHTML = homeRows.join("");
}

async function runSidecarNow(name) {
  try {
    const res = await apiFetch(`/api/automations/sidecar/${encodeURIComponent(name)}/run`, { method: "POST" });
    toast(`Đã kích hoạt Automation '${name}' (Job ${res.job.job_id})`, "ok");
    loadJobs();
  } catch (err) {
    toast("Không chạy được Automation: " + err.message, "err");
  }
}

async function runWinTask(taskName) {
  try {
    await apiFetch("/api/automations/wintask/run", {
      method: "POST",
      body: JSON.stringify({ task_name: taskName }),
    });
    toast(`Đã kích hoạt Windows Task ${taskName}`, "ok");
    loadJobs();
    setTimeout(loadAutomations, 2000);
  } catch (err) {
    toast("Lỗi chạy Windows Task: " + err.message, "err");
  }
}

/* ---------------- REPORT MODAL (FINAL VS FULL + MENTIONED FILES) ---------------- */
function switchReportView(view) {
  state.reportView = view;
  document.querySelectorAll("#report-mode-tabs .tab").forEach((b) => {
    b.classList.toggle("active", b.dataset.view === view);
  });
  renderReportModalBody();
}

function renderReportModalBody() {
  const data = state.reportModalData;
  if (!data) return;
  const md =
    state.reportView === "final"
      ? data.final_report_markdown || data.agent_markdown || ""
      : data.agent_markdown || data.final_report_markdown || "";
  document.getElementById("report-modal-body").innerHTML = renderMarkdown(md);
}

async function viewConversation(cid, silentRefresh = false) {
  if (!cid) return;
  if (!isConnectedMode() && state.previewData) {
    const demo = state.previewData.demo_conversations?.[cid] || state.previewData.demo_conversations?.["demo-w49"];
    if (!demo) return toast("Bản Netlify Preview chỉ có dữ liệu mẫu cho W49.", "err");
    state.reportModalData = demo;
    document.getElementById("report-modal-title").textContent = demo.title;
    document.getElementById("report-modal-meta").textContent = `Preview · ${demo.last_modified_vn}`;
    document.getElementById("report-files-bar").classList.add("hidden");
    openModal("modal-report");
    renderReportModalBody();
    return;
  }
  if (!silentRefresh) {
    state.reportView = "final";
    document.getElementById("report-modal-title").textContent = "Đang tải kết quả...";
    document.getElementById("report-modal-meta").textContent = cid;
    document.getElementById("report-files-bar").classList.add("hidden");
    document.getElementById("report-modal-body").innerHTML = "<p>Đang đọc từ Antigravity DB...</p>";
    document.querySelectorAll("#report-mode-tabs .tab").forEach((b) => {
      b.classList.toggle("active", b.dataset.view === "final");
    });
    openModal("modal-report");
  }
  try {
    const data = await apiFetch(`/api/conversations/${encodeURIComponent(cid)}`);
    state.reportModalData = data;
    document.getElementById("report-modal-title").textContent = stripEmoji(data.title || cid);
    const stTag = data.status === "CASCADE_RUN_STATUS_RUNNING" ? "Đang chạy" : "Hoàn thành";
    document.getElementById("report-modal-meta").textContent = `${stTag} · Cập nhật: ${data.last_modified_vn} · Steps: ${data.step_count}`;

    const md = data.final_report_markdown || data.agent_markdown || "";
    state.lastModalMarkdown = `[${stripEmoji(data.title)}]\n\n${stripEmoji(md).slice(0, 3500)}`;

    const filesBar = document.getElementById("report-files-bar");
    const mFiles = data.mentioned_files || [];
    if (mFiles.length > 0) {
      filesBar.innerHTML = mFiles
        .slice(0, 4)
        .map(
          (f) => `
          <span class="file-chip" title="${esc(f.full_path)}">
            ${esc(f.name)}
            ${IS_LOCAL ? `<button onclick="openReportFile('${esc(f.file_id)}')" title="Mở trên máy">Mở</button>` : ""}
            <a href="${apiUrl(withTokenQuery(`/api/reports/file/${esc(f.file_id)}`))}" target="_blank" title="Tải về">Tải</a>
          </span>`
        )
        .join("");
      filesBar.classList.remove("hidden");
    } else {
      filesBar.classList.add("hidden");
    }

    renderReportModalBody();
  } catch (err) {
    if (!silentRefresh) {
      document.getElementById("report-modal-body").innerHTML = `<p class="red-text">${esc(err.message)}</p>`;
    }
  }
}

document.getElementById("btn-modal-telegram").addEventListener("click", async () => {
  if (!state.lastModalMarkdown) return;
  try {
    await apiFetch("/api/telegram/send", {
      method: "POST",
      body: JSON.stringify({ text: state.lastModalMarkdown }),
    });
    toast("Đã gửi nội dung sang Telegram!", "ok");
  } catch (err) {
    toast("Lỗi gửi Telegram: " + err.message, "err");
  }
});

/* ---------------- AUDIT LOG, REPORTS HUB & DOWNLOADS ---------------- */
async function loadJobs() {
  const mode = document.getElementById("jobs-filter").value;
  try {
    const res = await apiFetch(`/api/jobs?mode=${encodeURIComponent(mode)}`);
    const rows = (res.jobs || [])
      .map((j) => {
        const mBadge =
          j.mode === "WRITE"
            ? `<span class="badge badge-write">GHI</span>`
            : j.mode === "DRY_RUN"
            ? `<span class="badge badge-dry">DRY-RUN</span>`
            : `<span class="badge badge-read">ĐỌC</span>`;
        const sBadge =
          j.status === "RUNNING"
            ? `<span class="badge badge-running">Đang chạy</span>`
            : j.status === "DONE"
            ? `<span class="badge badge-read">Xong</span>`
            : `<span class="badge badge-write">Lỗi</span>`;
        const cidBtn = j.conversation_id
          ? `<button class="btn btn-ghost btn-sm" onclick="viewConversation('${esc(j.conversation_id)}')">Xem log</button>`
          : (j.engine === "python" || j.engine === "direct") && j.status === "DONE"
          ? `<button class="btn btn-ghost btn-sm" onclick="viewPythonJobResult('${esc(j.job_id)}')">Xem kết quả</button>`
          : "";
        const fileBtn =
          j.files && j.files[0]
            ? `<a class="btn btn-ghost btn-sm" href="${apiUrl(withTokenQuery(`/api/downloads/file?name=${encodeURIComponent(j.files[0])}`))}" target="_blank">CSV</a>`
            : "";
        return `
        <tr>
          <td>${esc(j.created_at)}</td>
          <td>${mBadge}</td>
          <td><strong>${esc(stripEmoji(j.title))}</strong><div class="muted">${esc(stripEmoji(j.summary || j.error || ""))}</div></td>
          <td>${sBadge}</td>
          <td class="row-gap">${cidBtn}${fileBtn}</td>
        </tr>`;
      })
      .join("");
    document.getElementById("jobs-tbody").innerHTML =
      rows || "<tr><td colspan='5' class='muted'>Chưa có lệnh nào được chạy từ Web.</td></tr>";
  } catch (err) {
    console.error(err);
  }
}

function debounceLoadReports() {
  clearTimeout(state.reportDebounce);
  state.reportDebounce = setTimeout(loadReports, 220);
}

function renderReportRowHtml(f, isPreview = false) {
  const secKey = REPORT_SECTION[f.category] || "hethong";
  const secLabel = SECTION_LABELS[secKey] || "Hệ thống";
  const badgeCls =
    secKey === "kinhdoanh" ? "badge-read" : secKey === "branding" ? "badge-running" : "badge-dry";
  const badgeHtml = `<span class="badge ${badgeCls}">${esc(secLabel)} · ${esc(stripEmoji(f.source_label))}</span>`;
  if (isPreview) {
    return `<tr><td><strong>${esc(f.name)}</strong><div class="muted">${esc(f.folder_hint)}</div></td><td>${badgeHtml}</td><td>${esc(f.modified_vn)}</td><td><span class="muted">Local only</span></td></tr>`;
  }
  const openBtn = IS_LOCAL
    ? `<button class="btn btn-ghost btn-sm" onclick="openReportFile('${esc(f.file_id)}')" title="Mở trực tiếp trên máy">Mở</button>`
    : "";
  return `
    <tr>
      <td>
        <strong>${esc(f.name)}</strong>
        <div class="muted">${esc(f.folder_hint)} · ${(f.size_bytes / 1024).toFixed(1)} KB</div>
      </td>
      <td>${badgeHtml}</td>
      <td>${esc(f.modified_vn)}</td>
      <td>
        <div class="row-gap">
          ${openBtn}
          <a class="btn btn-ghost btn-sm" href="${apiUrl(withTokenQuery(`/api/reports/file/${esc(f.file_id)}`))}" target="_blank" title="Tải về">Tải</a>
        </div>
      </td>
    </tr>`;
}

function renderHomeReports() {
  const tb = document.getElementById("home-reports-tbody");
  if (!tb) return;
  const isPreview = !isConnectedMode();
  const top = (state.reportsAll || []).slice(0, 6);
  tb.innerHTML =
    top.map((f) => renderReportRowHtml(f, isPreview)).join("") ||
    "<tr><td colspan='4' class='muted'>Chưa có báo cáo nào.</td></tr>";
}

async function loadReports() {
  const cat = document.getElementById("reports-cat")?.value || "all";
  const q = document.getElementById("reports-search")?.value?.trim() || "";
  if (!isConnectedMode() && state.previewData) {
    const allFiles = state.previewData.reports || [];
    state.reportsAll = allFiles;
    renderHomeReports();
    let files = allFiles;
    if (cat !== "all") files = files.filter((x) => (REPORT_SECTION[x.category] || "hethong") === cat);
    if (q) {
      files = files.filter(
        (x) => x.name.toLowerCase().includes(q.toLowerCase()) || x.source_label.toLowerCase().includes(q.toLowerCase())
      );
    }
    document.getElementById("reports-tbody").innerHTML =
      files.map((f) => renderReportRowHtml(f, true)).join("") ||
      "<tr><td colspan='4' class='muted'>Chưa tìm thấy file báo cáo nào khớp bộ lọc.</td></tr>";
    return;
  }
  try {
    const res = await apiFetch(`/api/reports?category=all&q=${encodeURIComponent(q)}`);
    const allFiles = res.files || [];
    if (!q || !state.reportsAll.length) {
      state.reportsAll = allFiles;
      renderHomeReports();
    }
    const filtered =
      cat === "all" ? allFiles : allFiles.filter((f) => (REPORT_SECTION[f.category] || "hethong") === cat);
    const rows = filtered.map((f) => renderReportRowHtml(f, false)).join("");
    document.getElementById("reports-tbody").innerHTML =
      rows || "<tr><td colspan='4' class='muted'>Chưa tìm thấy file báo cáo nào khớp bộ lọc.</td></tr>";
  } catch (err) {
    console.error(err);
  }
}

async function openReportFile(fileId) {
  try {
    const res = await apiFetch(`/api/reports/open/${encodeURIComponent(fileId)}`, { method: "POST" });
    toast(`Đã mở file: ${res.opened}`, "ok");
  } catch (err) {
    toast("Không mở được file: " + err.message, "err");
  }
}

async function loadDownloads() {
  try {
    const res = await apiFetch("/api/downloads");
    const files = res.files || [];
    const sel = document.getElementById("in-vip-csv");
    if (!sel) return;
    const prev = sel.value;
    const csvs = files.filter((f) => f.name.toLowerCase().endsWith(".csv"));
    sel.innerHTML =
      csvs.map((f) => `<option value="${esc(f.name)}">${esc(f.name)}</option>`).join("") ||
      `<option value="">(Chưa có file CSV)</option>`;
    if (prev && csvs.some((f) => f.name === prev)) sel.value = prev;
  } catch (err) {
    console.error(err);
  }
}

/* ---------------- BRIDGE MODAL & INIT ---------------- */
function openBridgeModal() {
  document.getElementById("bridge-url-input").value = getBridgeUrl();
  document.getElementById("bridge-token-input").value = getBridgeToken();
  document.getElementById("bridge-status-msg").innerHTML = isBridgeConnected()
    ? `<span class="green-text">Đang kết nối tới <code>${esc(getBridgeUrl())}</code></span>`
    : `<span class="muted">Chưa cấu hình Bridge (đang ở chế độ Preview tĩnh).</span>`;
  openModal("modal-bridge");
}

async function saveAndConnectBridge() {
  const bUrl = document.getElementById("bridge-url-input").value.trim().replace(/\/+$/, "");
  const bTok = document.getElementById("bridge-token-input").value.trim();
  const msgEl = document.getElementById("bridge-status-msg");
  if (!bUrl || !bTok) {
    msgEl.innerHTML = `<span class="red-text">Vui lòng nhập đầy đủ Tunnel URL và Bridge Token.</span>`;
    return;
  }
  msgEl.innerHTML = "Đang kiểm tra kết nối qua Tunnel...";
  try {
    const resp = await fetch(`${bUrl}/api/health`, {
      headers: { "Content-Type": "application/json", "X-Bridge-Token": bTok },
    });
    const d = await resp.json().catch(() => ({}));
    if (!resp.ok || !d.ok) {
      throw new Error(d.error || `HTTP ${resp.status}`);
    }
    localStorage.setItem(BRIDGE_URL_KEY, bUrl);
    localStorage.setItem(BRIDGE_TOKEN_KEY, bTok);
    closeModal("modal-bridge");
    toast("Đã kết nối Bridge về máy công ty thành công!", "ok");
    await refreshAll();
    connectRealtimeSSE();
  } catch (err) {
    msgEl.innerHTML = `<span class="red-text">Kết nối thất bại: ${esc(err.message)}</span>`;
  }
}

async function disconnectBridge() {
  localStorage.removeItem(BRIDGE_URL_KEY);
  localStorage.removeItem(BRIDGE_TOKEN_KEY);
  stopRealtimeTimers();
  state.sseConnected = false;
  state.pollFailCount = 0;
  state.lastFingerprint = null;
  if (state.eventSource) {
    try {
      state.eventSource.close();
    } catch (_) {}
    state.eventSource = null;
  }
  closeModal("modal-bridge");
  toast("Đã ngắt kết nối Bridge — chuyển về chế độ Preview.");
  await refreshAll();
}

async function refreshAll() {
  const bridgeBtn = document.getElementById("btn-open-bridge");
  const banner = document.getElementById("preview-banner");
  if (!IS_LOCAL && bridgeBtn) bridgeBtn.classList.remove("hidden");

  if (!isConnectedMode()) {
    banner?.classList.remove("hidden");
    try {
      const resp = await fetch("/static/preview_snapshot.json");
      state.previewData = await resp.json();
    } catch (_) {}
    await Promise.all([loadHealth(), loadAutomations(), loadReports(), loadAppConfig()]);
    document.getElementById("jobs-tbody").innerHTML =
      "<tr><td colspan='5' class='muted'>Chế độ Netlify Preview không lưu lịch sử lệnh live.</td></tr>";
    return;
  }

  banner?.classList.add("hidden");
  await Promise.all([loadHealth(), loadAutomations(), loadJobs(), loadReports(), loadDownloads(), loadIntegrationsStatus(false), loadAppConfig()]);
}

function toggleOutlookCategory(catName) {
  state.outlookExpandedCat = state.outlookExpandedCat === catName ? "ALL" : catName;
  renderOutlookResultView();
}

function renderOutlookResultView() {
  const r = state.lastOutlookData;
  const job = state.lastOutlookJob || { title: "Lọc thư đến Outlook" };
  if (!r) return;
  const meta = r.metadata || {};
  const warnHtml = r.excel_locked_warning ? `<div class="alert-banner alert-warning">${esc(r.excel_locked_warning)}</div>` : "";
  const kpis = `
    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi-lbl">Tổng email trong phạm vi</div><div class="kpi-val">${fmtNum(meta.total_24h || 0)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">Khác nhóm / spam đã loại</div><div class="kpi-val">${fmtNum((meta.multi_turn_excluded_count || 0) + (meta.single_excluded_count || 0))}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">Email phù hợp (${esc(r.filter_source === "support_group" ? "support@" : "Inbox")})</div><div class="kpi-val green-text">${fmtNum(r.total_leads || 0)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">File Excel 2 sheet</div><div class="kpi-val" style="font-size:14px">${esc(r.xlsx_file || "-")}</div></div>
    </div>`;

  const selectedCat = state.outlookExpandedCat || "ALL";
  const allLeads = r.leads || [];
  const catRows = Object.entries(r.category_counts || {})
    .map(([k, v]) => {
      const active = selectedCat === k ? "cat-row-active" : "";
      const safeK = esc(k).replace(/'/g, "\\'");
      return `<tr class="cat-row-btn ${active}" onclick="toggleOutlookCategory('${safeK}')">
        <td><strong>${esc(k)}</strong> <span class="muted" style="font-size:11.5px">(Bấm để ${selectedCat === k ? "hiện tất cả" : "xem tiêu đề email"})</span></td>
        <td class="num"><strong>${fmtNum(v)}</strong></td>
      </tr>`;
    })
    .join("");

  const filteredLeads = selectedCat && selectedCat !== "ALL"
    ? allLeads.map((x, idx) => ({ x, idx })).filter(({ x }) => x.category === selectedCat)
    : allLeads.map((x, idx) => ({ x, idx }));

  const leadRows = filteredLeads
    .map(({ x, idx }) => `
      <tr>
        <td>${idx + 1}</td>
        <td><span class="badge ${x.priority === "Cao" ? "badge-write" : "badge-dry"}">${esc(x.priority)}</span></td>
        <td>${esc(x.category)}</td>
        <td>${esc(x.received_time)}</td>
        <td><strong>${esc(x.sender_name)}</strong><br/><span class="muted">${esc(x.sender_email)}</span></td>
        <td><strong>${esc(x.subject)}</strong><br/><span class="muted">${esc(x.summary)}</span></td>
        <td style="white-space:nowrap">
          <div class="row-gap">
            <button class="btn btn-primary btn-sm" type="button" onclick="openEmailReader(${idx})">Đọc nội dung</button>
            <button class="btn btn-ghost btn-sm" type="button" onclick="openEmailInOutlook(${idx})">Mở Outlook</button>
          </div>
        </td>
      </tr>`)
    .join("");

  const xlsxLink = r.xlsx_file
    ? `<p style="margin:6px 0 12px"><a class="btn btn-ghost btn-sm" href="${esc(apiUrl(withTokenQuery(`/api/downloads/file?name=${encodeURIComponent(r.xlsx_file)}`)))}" target="_blank">Tải báo cáo Excel (.xlsx 2 sheet)</a></p>`
    : "";

  const filterBadge = selectedCat && selectedCat !== "ALL"
    ? `Đang lọc nhóm: "${selectedCat}" (${filteredLeads.length} email) · <button class="btn btn-ghost btn-sm" type="button" onclick="toggleOutlookCategory('ALL')">Hiện tất cả (${allLeads.length})</button>`
    : `Tất cả ${allLeads.length}/${fmtNum(r.total_leads || 0)} email`;

  showResultPanel(
    job.title,
    r.summary || job.summary,
    `${warnHtml}${kpis}${xlsxLink}
    <h4>Phân bổ theo 4 nhóm tiêu chí (bấm vào từng dòng để mở danh sách tiêu đề &amp; đọc mail)</h4>
    <div class="table-wrap" style="margin-bottom:14px"><table class="data-table"><thead><tr><th>Nhóm tiêu chí</th><th class="num">Số lượng</th></tr></thead><tbody>${catRows}</tbody></table></div>
    <div class="kd-toolbar-row"><h4 style="margin:0">Chi tiết email</h4><div style="font-size:12.5px">${filterBadge}</div></div>
    <div class="table-wrap max-h"><table class="data-table"><thead><tr><th>#</th><th>Ưu tiên</th><th>Nhóm</th><th>Thời gian</th><th>Người gửi</th><th>Tiêu đề &amp; Tóm tắt</th><th>Thao tác đọc mail</th></tr></thead><tbody>${leadRows || "<tr><td colspan='7' class='muted'>Không có email phù hợp trong nhóm này.</td></tr>"}</tbody></table></div>`,
    { summaryText: r.summary || job.summary, csvFile: r.csv_file }
  );
}

async function openEmailReader(leadIdx) {
  const leads = state.lastOutlookData?.leads || [];
  const item = leads[leadIdx];
  if (!item) return;
  state.currentEmailEntryId = item.entry_id || "";
  document.getElementById("email-view-subject").textContent = item.subject || "(Không tiêu đề)";
  document.getElementById("email-view-meta").textContent = `${item.sender_name} <${item.sender_email}> · ${item.received_time} · To: ${item.to_line || "-"}`;
  document.getElementById("email-view-body").textContent = item.body_preview || item.summary || "Đang tải nội dung đầy đủ từ Outlook...";
  const webLink = document.getElementById("btn-email-web-link");
  if (webLink) {
    const q = encodeURIComponent(item.subject || item.sender_email || "");
    webLink.href = `https://outlook.office.com/mail/search/query/${q}`;
  }
  openModal("modal-email-view");
  if (item.entry_id && isConnectedMode()) {
    try {
      const res = await apiFetch("/api/outlook/email-body", {
        method: "POST",
        body: JSON.stringify({ entry_id: item.entry_id }),
      });
      if (res.ok) {
        const atts = (res.attachments || []).length ? `\n\n[File đính kèm: ${res.attachments.join(", ")}]` : "";
        document.getElementById("email-view-body").textContent = (res.body || "(Email không có nội dung văn bản thuần — vui lòng bấm 'Mở trực tiếp trên Outlook Classic' để xem nguyên bản.)") + atts;
      }
    } catch (_) {}
  }
}

async function openEmailInOutlook(leadIdx) {
  const item = (state.lastOutlookData?.leads || [])[leadIdx];
  if (!item?.entry_id) return toast("Email này chưa có EntryID để mở trực tiếp.", "err");
  await openOutlookEntryById(item.entry_id);
}

async function openCurrentEmailInOutlook() {
  if (!state.currentEmailEntryId) return toast("Thiếu EntryID email.", "err");
  await openOutlookEntryById(state.currentEmailEntryId);
}

async function openOutlookEntryById(entryId) {
  if (!isConnectedMode()) return toast("Cần kết nối Bridge tới máy công ty đang chạy Outlook Classic.", "err");
  try {
    const res = await apiFetch("/api/outlook/open-email", {
      method: "POST",
      body: JSON.stringify({ entry_id: entryId }),
    });
    toast(res.message || "Đã mở cửa sổ email trong Outlook Classic!", "ok");
  } catch (err) {
    toast("Không mở được trong Outlook Classic: " + err.message, "err");
  }
}

function renderPreDocResultView() {
  const r = state.lastPreDocData;
  const job = state.lastPreDocJob || { title: "Pre-Doc Check CMS" };
  if (!r) return;
  const kpis = `
    <div class="kpi-row">
      <div class="kpi-box"><div class="kpi-lbl">Đơn đã chốt chưa vào TK/Lô/Xe</div><div class="kpi-val">${fmtNum(r.orders_count || 0)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">Tổng số mục hàng cần check</div><div class="kpi-val">${fmtNum(r.items_count || 0)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">Mục thiếu Mã HS Doc</div><div class="kpi-val ${r.missing_hs_count > 0 ? "red-text" : "green-text"}">${fmtNum(r.missing_hs_count || 0)}</div></div>
      <div class="kpi-box"><div class="kpi-lbl">Đã xếp xe chưa có TK/Lô</div><div class="kpi-val amber-text">${fmtNum(r.car_no_file_orders_count || 0)} đơn</div></div>
    </div>`;
  const itemRows = (r.items || [])
    .map(
      (it, idx) => `
    <tr>
      <td>${idx + 1}</td>
      <td><a href="${esc(it.cms_link)}" target="_blank"><strong>${esc(it.order_code)}</strong></a></td>
      <td>${esc(it.doc_name || "-")}</td>
      <td><code>${esc(it.doc_hscode || "THIẾU")}</code></td>
      <td class="num">${fmtNum(it.qty)} ${esc(it.unit)}</td>
      <td class="num">${it.doc_price ? fmtNum(it.doc_price) : "-"}</td>
      <td><span class="badge ${it.doc_hscode ? "badge-read" : "badge-write"}">${esc(it.warnings)}</span></td>
      <td>${it.product_id ? `<button class="btn btn-ghost btn-sm" type="button" onclick="openPreDocEditModal(${idx})">Sửa</button>` : "-"}</td>
    </tr>`
    )
    .join("");
  showResultPanel(
    job.title,
    r.summary || job.summary,
    `${kpis}
    <h4>Chi tiết từng Mục hàng cho Phòng Doc (${(r.items || []).length} mục — bấm Sửa để ghi trực tiếp lên CMS)</h4>
    <div class="table-wrap max-h">
      <table class="data-table"><thead><tr><th>#</th><th>Mã đơn</th><th>Tên hàng hóa (DocName)</th><th>Mã HS Doc</th><th class="num">SL</th><th class="num">Đơn giá</th><th>Cảnh báo</th><th>Sửa CMS</th></tr></thead><tbody>${itemRows || "<tr><td colspan='8' class='muted'>Không có mục hàng.</td></tr>"}</tbody></table>
    </div>`,
    { summaryText: r.summary || job.summary, csvFile: r.csv_file }
  );
}

function openPreDocEditModal(idx) {
  const items = state.lastPreDocData?.items || [];
  const it = items[idx];
  if (!it) return;
  state.editingPreDocIdx = idx;
  document.getElementById("edit-pd-meta").textContent = `Đơn ${it.order_code} · Mục #${it.item_no} (ProductId=${it.product_id}) · CSKH: ${it.cskh || "-"}`;
  document.getElementById("edit-pd-doc-name").value = it.doc_name || "";
  document.getElementById("edit-pd-hscode").value = it.doc_hscode || "";
  document.getElementById("edit-pd-unit").value = it.unit || "";
  document.getElementById("edit-pd-country").value = it.country_code || it.country || "";
  document.getElementById("edit-pd-status").innerHTML = "";
  openModal("modal-predoc-edit");
}

async function submitPreDocUpdate() {
  const idx = state.editingPreDocIdx;
  const items = state.lastPreDocData?.items || [];
  const it = items[idx];
  if (!it || !it.product_id) return;

  const newDoc = document.getElementById("edit-pd-doc-name").value.trim();
  const newHs = document.getElementById("edit-pd-hscode").value.trim();
  const newUnit = document.getElementById("edit-pd-unit").value.trim();
  const newCountry = document.getElementById("edit-pd-country").value.trim();

  const updates = {};
  if (newDoc !== (it.doc_name || "")) updates.doc_name = newDoc;
  if (newHs !== (it.doc_hscode || "")) updates.doc_hscode = newHs;
  if (newUnit !== (it.unit || "")) updates.doc_unit_package = newUnit;
  if (newCountry && newCountry !== (it.country_code || it.country || "")) updates.country_code = newCountry;

  const stEl = document.getElementById("edit-pd-status");
  if (!Object.keys(updates).length) {
    if (stEl) stEl.innerHTML = "<span class='muted'>Chưa có thay đổi nào so với dữ liệu hiện tại trên CMS.</span>";
    return;
  }

  const btn = document.getElementById("btn-save-predoc-cms");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Đang ghi lên CMS...";
  }
  try {
    const res = await apiFetch("/api/actions/pre-doc-update-item", {
      method: "POST",
      body: JSON.stringify({
        product_id: it.product_id,
        order_id: it.order_id,
        order_code: it.order_code,
        updates,
      }),
    });
    if (!res.ok) throw new Error(res.error || "Cập nhật thất bại");
    if (updates.doc_name !== undefined) it.doc_name = updates.doc_name;
    if (updates.doc_hscode !== undefined) it.doc_hscode = updates.doc_hscode;
    if (updates.doc_unit_package !== undefined) it.unit = updates.doc_unit_package;
    if (updates.country_code !== undefined) it.country_code = updates.country_code;

    const warns = [];
    if (!it.doc_hscode) warns.push("Thiếu Mã HS");
    if (!it.doc_name) warns.push("Thiếu Tên Doc");
    if (!it.invoice_name) warns.push("Thiếu Tên Hóa đơn");
    it.warnings = warns.length ? warns.join(", ") : "Đủ cơ bản";
    state.lastPreDocData.missing_hs_count = items.filter((x) => !x.doc_hscode).length;

    closeModal("modal-predoc-edit");
    renderPreDocResultView();
    loadJobs();
    toast(res.result?.summary || "Đã cập nhật trực tiếp lên CMS!", "ok");
  } catch (err) {
    if (stEl) stEl.innerHTML = `<span class="red-text">${esc(err.message)}</span>`;
    toast("Lỗi cập nhật CMS: " + err.message, "err");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.textContent = "Lưu & Cập nhật lên CMS";
    }
  }
}

function resolveSubtabEntry(viewName, subOrSlug) {
  const map = SUBTAB_MAP[viewName];
  if (!map) return null;
  if (subOrSlug) {
    if (map[subOrSlug]) return { slug: subOrSlug, ...map[subOrSlug] };
    const byId = Object.entries(map).find(([, v]) => v.id === subOrSlug);
    if (byId) return { slug: byId[0], ...byId[1] };
  }
  const firstKey = Object.keys(map)[0];
  return firstKey ? { slug: firstKey, ...map[firstKey] } : null;
}

function showView(name, subOrSlug) {
  const viewName = VIEWS.includes(name) ? name : "home";
  const subEntry = resolveSubtabEntry(viewName, subOrSlug);
  const prevSubKey = state.activeSubtab;
  const nextSubKey = subEntry ? `${viewName}/${subEntry.slug}` : viewName;

  state.activeView = viewName;
  state.activeSubtab = nextSubKey;

  if (prevSubKey && prevSubKey !== nextSubKey) {
    document.getElementById("result-panel")?.classList.add("hidden");
  }

  for (const v of VIEWS) {
    const viewEl = document.getElementById(`view-${v}`);
    const isTargetView = v === viewName;
    viewEl?.classList.toggle("hidden", !isTargetView);
    if (isTargetView && viewName !== "home" && subEntry) {
      viewEl?.querySelectorAll(":scope > .panel").forEach((p) => {
        p.classList.toggle("hidden", p.id !== subEntry.id);
      });
    }
  }

  document.querySelectorAll(".sidebar .nav-item:not(.nav-sub)").forEach((el) => {
    el.classList.toggle("active", el.dataset.view === viewName);
  });
  document.querySelectorAll(".sidebar .nav-item.nav-sub").forEach((el) => {
    el.classList.toggle("active", Boolean(subEntry && el.dataset.subtab === subEntry.id));
  });

  const titleEl = document.getElementById("page-title");
  if (titleEl) {
    titleEl.textContent = subEntry ? subEntry.title : VIEW_TITLES[viewName] || "Tổng quan";
  }

  const targetHash = subEntry ? `#/${viewName}/${subEntry.slug}` : `#/${viewName}`;
  localStorage.setItem("erk_last_view", targetHash.replace(/^#\/?/, ""));
  if (!location.hash.includes("bridge=") && location.hash !== targetHash) {
    history.replaceState(null, "", targetHash);
  }
  document.body.classList.remove("sidebar-open");
  window.scrollTo({ top: 0, behavior: "auto" });

  if (nextSubKey === "quantri/thuvien" && !state.libraryLoaded && isConnectedMode()) {
    loadLibrary(false);
  }
}

async function loadLibrary(force) {
  const q = (document.getElementById("in-lib-search")?.value || "").trim();
  const catSel = document.getElementById("in-lib-cat");
  const category = catSel?.value || "ALL";
  const stEl = document.getElementById("lib-docs-status");
  const bodyEl = document.getElementById("lib-docs-body");
  if (!bodyEl) return;

  if (!isConnectedMode()) {
    if (stEl) stEl.textContent = "Chưa kết nối Local Bridge Server.";
    return;
  }
  if (stEl) stEl.textContent = "Đang quét danh mục SOP, Quy chế & Biểu mẫu PKD...";
  try {
    const params = new URLSearchParams({ q, category });
    const res = await apiFetch(`/api/library/list?${params.toString()}`);
    state.libraryLoaded = true;
    state.libraryDocs = res.docs || [];

    if (catSel && (catSel.options.length <= 1 || force)) {
      const prevVal = catSel.value;
      const opts = ['<option value="ALL">Tất cả nhóm tài liệu</option>']
        .concat((res.categories || []).map((c) => `<option value="${esc(c)}">${esc(c)}</option>`))
        .join("");
      catSel.innerHTML = opts;
      if ([...catSel.options].some((o) => o.value === prevVal)) catSel.value = prevVal;
    }

    if (stEl) {
      stEl.textContent = `Hiển thị ${res.total || 0} / ${res.all_total || 0} tài liệu nội bộ PKD.`;
    }
    if (!state.libraryDocs.length) {
      bodyEl.innerHTML = `<tr><td colspan="6" class="muted">Không tìm thấy tài liệu phù hợp bộ lọc.</td></tr>`;
      return;
    }
    bodyEl.innerHTML = state.libraryDocs
      .map((d) => {
        const dlUrl = apiUrl(withTokenQuery(`/api/library/download/${encodeURIComponent(d.doc_id)}`));
        const previewBtn = d.previewable
          ? `<button class="btn btn-primary btn-sm" type="button" onclick="openLibraryDoc('${esc(d.doc_id)}')">Xem nhanh</button>`
          : `<span class="muted" style="font-size:12px">Tải file</span>`;
        return `
        <tr>
          <td><strong>${esc(d.name)}</strong><br/><span class="muted" style="font-size:11px">${esc(d.location)}</span></td>
          <td><span class="badge badge-dry">${esc(d.category)}</span></td>
          <td><code>${esc(d.ext)}</code></td>
          <td class="num">${d.size_kb} KB</td>
          <td>${esc(d.modified)}</td>
          <td style="text-align:right;white-space:nowrap">
            ${previewBtn}
            <a class="btn btn-ghost btn-sm" href="${dlUrl}" download>Tải về</a>
          </td>
        </tr>`;
      })
      .join("");
  } catch (err) {
    if (stEl) stEl.innerHTML = `<span class="red-text">Lỗi tải thư viện: ${esc(err.message)}</span>`;
  }
}

async function openLibraryDoc(docId) {
  const titleEl = document.getElementById("modal-doc-title");
  const metaEl = document.getElementById("modal-doc-meta");
  const bodyEl = document.getElementById("modal-doc-body");
  const dlBtn = document.getElementById("btn-doc-download");
  if (!bodyEl) return;

  titleEl.textContent = "Đang mở tài liệu...";
  metaEl.textContent = "";
  bodyEl.innerHTML = `<p class="muted">Đang trích xuất nội dung file từ máy chủ nội bộ...</p>`;
  dlBtn?.classList.add("hidden");
  openModal("modal-doc-view");

  try {
    const res = await apiFetch(`/api/library/read/${encodeURIComponent(docId)}`);
    const doc = res.doc || {};
    titleEl.textContent = doc.name || "Tài liệu PKD";
    metaEl.textContent = `${doc.category || ""} · ${doc.ext || ""} · ${doc.size_kb || 0} KB · Cập nhật ${doc.modified || ""}`;
    if (dlBtn) {
      dlBtn.href = apiUrl(withTokenQuery(`/api/library/download/${encodeURIComponent(docId)}`));
      dlBtn.classList.remove("hidden");
    }
    if (res.mode === "markdown") {
      bodyEl.innerHTML = `<div class="report-scroll" style="background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;padding:14px">${renderMarkdown(res.content || "")}</div>`;
    } else {
      bodyEl.innerHTML = `<pre style="white-space:pre-wrap;word-break:break-word;font-family:inherit;font-size:13px;line-height:1.55;background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:14px;margin:0">${esc(res.content || "(Trống)")}</pre>`;
    }
  } catch (err) {
    bodyEl.innerHTML = `<p class="red-text">Không đọc được tài liệu: ${esc(err.message)}</p>`;
  }
}

document.getElementById("sidebar")?.addEventListener("click", (ev) => {
  const item = ev.target.closest(".nav-item[data-view]");
  if (!item) return;
  ev.preventDefault();
  showView(item.dataset.view, item.dataset.subtab || item.dataset.slug || "");
});

document.getElementById("btn-menu")?.addEventListener("click", () => {
  document.body.classList.toggle("sidebar-open");
});

document.getElementById("btn-refresh-all").addEventListener("click", () => {
  refreshAll();
  toast("Đã làm mới dữ liệu");
});

function navigateFromHash() {
  const rawHash = (location.hash || "").replace(/^#\/?/, "").trim();
  const saved = (localStorage.getItem("erk_last_view") || "").trim();
  const route = rawHash && !rawHash.includes("bridge=") ? rawHash : saved || "home";
  const [v, s] = route.split("/");
  showView(VIEWS.includes(v) ? v : "home", s || "");
}

window.addEventListener("hashchange", navigateFromHash);

function fmtVnDate(d) {
  const dd = String(d.getDate()).padStart(2, "0");
  const mm = String(d.getMonth() + 1).padStart(2, "0");
  const yyyy = d.getFullYear();
  return `${dd}/${mm}/${yyyy}`;
}

(function initView() {
  navigateFromHash();
  if (document.getElementById("qq-items-body") && !document.getElementById("qq-items-body").children.length) {
    addQuickQuoteRow({ name: "Mặt hàng mẫu 1", qty: 10, value: 50000000, currency: "VND", tax_nk_pct: 0, tax_other_pct: 0, vat_pct: 8 });
  }
  const now = new Date();
  const past90 = new Date(now.getTime() - 90 * 86400000);
  const fnFrom = document.getElementById("in-mk-fn-from");
  const fnTo = document.getElementById("in-mk-fn-to");
  const rkFrom = document.getElementById("in-mk-rk-from");
  const rkTo = document.getElementById("in-mk-rk-to");
  if (fnFrom && !fnFrom.value) fnFrom.value = fmtVnDate(past90);
  if (fnTo && !fnTo.value) fnTo.value = fmtVnDate(now);
  if (rkFrom && !rkFrom.value) rkFrom.value = fmtVnDate(past90);
  if (rkTo && !rkTo.value) rkTo.value = fmtVnDate(now);
  initAuthGate();
})();

refreshAll();
if (isConnectedMode()) {
  connectRealtimeSSE();
}
