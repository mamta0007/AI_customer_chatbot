/* ============================================================
   Helpdesk Console — application logic
   Talks to the FastAPI backend described in the project docs:
   /register /login /refresh /logout /forgot-password /reset-password
   /chat  /my-tickets  /faqs  /admin-upload  /admin/create-agent
   ============================================================ */

(() => {
  "use strict";

  // ---- state (kept in memory only — no localStorage/sessionStorage) ----
  const state = {
    apiBase: "http://192.168.1.51:8000",
    accessToken: null,
    refreshToken: null,
    user: { email: null, role: null },
  };

  // ---- element refs ----
  const el = (id) => document.getElementById(id);
  const authScreen = el("authScreen");
  const appShell = el("appShell");
  const whoBox = el("whoBox");
  const toast = el("toast");

  // ============================================================
  // Helpers
  // ============================================================

  function showToast(message, kind = "") {
    toast.textContent = message;
    toast.className = "toast" + (kind ? " " + kind : "");
    toast.hidden = false;
    clearTimeout(showToast._t);
    showToast._t = setTimeout(() => (toast.hidden = true), 3500);
  }

  function decodeJwt(token) {
    try {
      const payload = token.split(".")[1];
      const json = atob(payload.replace(/-/g, "+").replace(/_/g, "/"));
      return JSON.parse(json);
    } catch (e) {
      return {};
    }
  }

  async function api(path, { method = "GET", body, isForm = false, auth = true } = {}) {
    const headers = {};
    if (!isForm) headers["Content-Type"] = "application/json";
    if (auth && state.accessToken) headers["Authorization"] = "Bearer " + state.accessToken;

    let res;
    try {
      res = await fetch(state.apiBase + path, {
        method,
        headers,
        body: isForm ? body : body ? JSON.stringify(body) : undefined,
      });
    } catch (err) {
      throw new Error("Could not reach " + state.apiBase + " — check the API connection settings.");
    }

    // auto-refresh once on 401
    if (res.status === 401 && auth && state.refreshToken && path !== "/refresh") {
      const refreshed = await tryRefresh();
      if (refreshed) return api(path, { method, body, isForm, auth });
    }

    let data = null;
    const text = await res.text();
    try { data = text ? JSON.parse(text) : null; } catch (e) { data = text; }

    if (!res.ok) {
      const message = formatApiError(data, res.statusText);
      throw new Error(message);
    }
    return data;
  }

  function formatApiError(data, fallback) {
    const detail = data && data.detail;
    if (!detail) return fallback || "Request failed";
    if (typeof detail === "string") return detail;
    // FastAPI/Pydantic validation errors: array of {loc, msg, type}
    if (Array.isArray(detail)) {
      return detail
        .map((d) => {
          const field = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : "field";
          return `${field}: ${d.msg || "invalid value"}`;
        })
        .join(" · ");
    }
    return JSON.stringify(detail);
  }

  async function tryRefresh() {
    try {
      const data = await api("/refresh", {
        method: "POST",
        body: { refresh_token: state.refreshToken },
        auth: false,
      });
      if (data && data.access_token) {
        state.accessToken = data.access_token;
        if (data.refresh_token) state.refreshToken = data.refresh_token;
        return true;
      }
    } catch (e) { /* fall through */ }
    return false;
  }

  function applyRoleVisibility() {
    const isAdmin = state.user.role === "admin";
    document.querySelectorAll(".admin-only").forEach((n) => (n.hidden = !isAdmin));
    const chip = el("roleChip");
    chip.textContent = state.user.role || "customer";
    chip.className = "role-chip" + (state.user.role ? " " + state.user.role : "");
  }

  function enterApp() {
    authScreen.hidden = true;
    appShell.hidden = false;
    whoBox.hidden = false;
    el("whoEmail").textContent = state.user.email || "";
    applyRoleVisibility();
    loadTickets();
    if (state.user.role === "admin") loadFaqs();
  }

  function exitApp() {
    state.accessToken = null;
    state.refreshToken = null;
    state.user = { email: null, role: null };
    appShell.hidden = true;
    whoBox.hidden = true;
    authScreen.hidden = false;
    el("loginForm").reset();
  }

  // ============================================================
  // Settings drawer / connection check
  // ============================================================

  const drawer = el("settingsDrawer");
  el("settingsBtn").addEventListener("click", () => {
    el("apiBaseInput").value = state.apiBase;
    drawer.hidden = false;
  });
  el("closeDrawer").addEventListener("click", () => (drawer.hidden = true));
  el("saveApiBase").addEventListener("click", async () => {
    const val = el("apiBaseInput").value.trim().replace(/\/$/, "");
    if (!val) return;
    state.apiBase = val;
    el("connLabel").textContent = val.replace(/^https?:\/\//, "");
    await pingApi();
  });

  async function pingApi() {
    const dot = el("connDot");
    const status = el("pingStatus");
    dot.className = "dot";
    status.textContent = "Checking " + state.apiBase + " …";
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 5000);
    try {
      // any HTTP response (even 404) proves the server is reachable —
      // "/" may simply not be a defined route on the backend
      await fetch(state.apiBase + "/", { method: "GET", signal: controller.signal });
      dot.className = "dot ok";
      status.textContent = "Reachable.";
    } catch (e) {
      dot.className = "dot bad";
      if (e.name === "AbortError") {
        status.textContent = "Timed out after 5s — the server isn't responding. Check it's running with --host 0.0.0.0 and reachable on your network.";
      } else {
        status.textContent = "Could not reach this address (CORS or network error). Check the browser console for details.";
      }
    } finally {
      clearTimeout(timeout);
    }
  }
  pingApi();

  // ============================================================
  // Reset password (arrives via emailed link: ?token=...)
  // ============================================================

  (function initResetScreen() {
    const params = new URLSearchParams(window.location.search);
    const token = params.get("token");
    if (!token) return;

    el("authScreen").hidden = true;
    el("resetScreen").hidden = false;

    el("resetForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = new FormData(e.target);
      const password = f.get("password");
      const confirm_password = f.get("confirm_password");
      setMsg("resetMsg", "Saving…");
      try {
        await api(`/reset-password?token=${encodeURIComponent(token)}`, {
          method: "POST",
          auth: false,
          body: { password, confirm_password },
        });
        setMsg("resetMsg", "Password updated. You can log in now.", "ok");
        setTimeout(() => {
          window.location.href = window.location.pathname; // drop ?token= and go to login
        }, 1500);
      } catch (err) {
        setMsg("resetMsg", err.message, "error");
      }
    });
  })();

  // ============================================================
  // Auth screen — tabs
  // ============================================================

  document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      tab.classList.add("active");
      document.querySelector(`.tab-panel[data-panel="${tab.dataset.tab}"]`).classList.add("active");
    });
  });

  function setMsg(elId, text, kind) {
    const node = el(elId);
    node.textContent = text;
    node.className = "form-msg" + (kind ? " " + kind : "");
  }

  function withBusyButton(form, fn) {
    return async (e) => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const original = btn ? btn.textContent : null;
      if (btn) { btn.disabled = true; btn.textContent = "Please wait…"; }
      try {
        await fn(e);
      } finally {
        if (btn) { btn.disabled = false; btn.textContent = original; }
      }
    };
  }

  el("loginForm").addEventListener("submit", withBusyButton(el("loginForm"), async (e) => {
    const f = new FormData(e.target);
    setMsg("loginMsg", "Logging in…");
    try {
      const data = await api("/login", {
        method: "POST",
        auth: false,
        body: { email: f.get("email"), password: f.get("password") },
      });
      state.accessToken = data.access_token || data.token;
      state.refreshToken = data.refresh_token || null;
      const claims = decodeJwt(state.accessToken || "");
      state.user.email = f.get("email");
      state.user.role = data.role || claims.role || "customer";
      setMsg("loginMsg", "");
      enterApp();
    } catch (err) {
      setMsg("loginMsg", err.message, "error");
    }
  }));

  el("registerForm").addEventListener("submit", withBusyButton(el("registerForm"), async (e) => {
    const f = new FormData(e.target);
    setMsg("registerMsg", "Creating account…");
    try {
      await api("/register", {
        method: "POST",
        auth: false,
        body: {
          name: f.get("name"),
          email: f.get("email"),
          password: f.get("password"),
          confirm_password: f.get("confirm_password"),
        },
      });
      setMsg("registerMsg", "Account created — check your email to activate it, then log in.", "ok");
      e.target.reset();
    } catch (err) {
      setMsg("registerMsg", err.message, "error");
    }
  }));

  el("forgotForm").addEventListener("submit", withBusyButton(el("forgotForm"), async (e) => {
    const f = new FormData(e.target);
    setMsg("forgotMsg", "Sending…");
    try {
      await api("/forgot-password", {
        method: "POST",
        auth: false,
        body: { email: f.get("email") },
      });
      setMsg("forgotMsg", "If that email exists, a reset link is on its way.", "ok");
    } catch (err) {
      setMsg("forgotMsg", err.message, "error");
    }
  }));

  el("logoutBtn").addEventListener("click", async () => {
    try { await api("/logout", { method: "POST", body: { refresh_token: state.refreshToken } }); } catch (e) { /* ignore */ }
    exitApp();
    showToast("Logged out");
  });

  // ============================================================
  // Side nav / views
  // ============================================================

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
      btn.classList.add("active");
      el("view-" + btn.dataset.view).classList.add("active");
      if (btn.dataset.view === "tickets") loadTickets();
      if (btn.dataset.view === "faqs") loadFaqs();
    });
  });

  // ============================================================
  // Chat
  // ============================================================

  const messages = el("messages");

  function addMessage({ role, text, source, ticketId, score }) {
    const empty = messages.querySelector(".empty-state");
    if (empty) empty.remove();

    const wrap = document.createElement("div");
    wrap.className = "msg " + (role === "user" ? "user" : "ai");

    if (role !== "user" && source) {
      const stamp = document.createElement("span");
      stamp.className = "stamp " + source.toLowerCase();
      stamp.textContent = source;
      if (state.user.role === "admin" && typeof score === "number") {
        stamp.textContent += ` · ${score.toFixed(2)}`;
        stamp.title = "Similarity score (visible to admins only)";
      }
      wrap.appendChild(stamp);
    }

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);

    if (ticketId) {
      const note = document.createElement("div");
      note.className = "ticket-note";
      note.textContent = `Ticket #${ticketId} opened — check "My tickets" for details`;
      wrap.appendChild(note);
    }

    messages.appendChild(wrap);
    messages.scrollTop = messages.scrollHeight;
  }

  el("chatForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = el("chatInput");
    const question = input.value.trim();
    if (!question) return;
    addMessage({ role: "user", text: question });
    input.value = "";
    input.disabled = true;
    try {
      const data = await api("/chat", { method: "POST", body: { question } });
      addMessage({
        role: "ai",
        text: data.answer || "No answer returned.",
        source: data.source || "AI",
        ticketId: data.ticket_id || null,
        score: data.score,
      });
      if (data.ticket_id) showToast("A support ticket was created for this issue.");
    } catch (err) {
      addMessage({ role: "ai", text: "Something went wrong: " + err.message, source: "ERROR" });
    } finally {
      input.disabled = false;
      input.focus();
    }
  });

  el("endChatBtn").addEventListener("click", async () => {
    try {
      await api("/chat-closed", { method: "PUT" });
      showToast("Chat session ended.", "ok");
      addMessage({ role: "ai", text: "This conversation has been closed. Send a new message to start a fresh session.", source: "SYSTEM" });
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  // ============================================================
  // Tickets
  // ============================================================

  async function loadTickets() {
    const list = el("ticketList");
    list.innerHTML = '<p class="hint">Loading…</p>';
    try {
      const data = await api("/my-tickets");
      const tickets = Array.isArray(data) ? data : data.tickets || [];
      if (!tickets.length) {
        list.innerHTML = '<p class="hint">No tickets yet — ask a question the AI can\'t answer and one will show up here.</p>';
        return;
      }
      list.innerHTML = "";
      tickets.forEach((t) => {
        const card = document.createElement("div");
        card.className = "ticket-card";
        const status = (t.status || "open").toLowerCase();
        card.innerHTML = `
          <div class="ticket-card-top">
            <span class="ticket-id">#${t.id ?? "—"}</span>
            <span class="badge ${status}">${t.status || "open"}</span>
          </div>
          <div class="ticket-issue">${escapeHtml(t.issue || t.question || "")}</div>
          <div class="ticket-meta">
            <span>Category <b>${escapeHtml(t.category || "—")}</b></span>
            <span>Priority <b>${escapeHtml(t.priority || "—")}</b></span>
            <span>Sentiment <b>${escapeHtml(t.sentiment || "—")}</b></span>
            <span>Agent <b>${escapeHtml(t.assigned_agent || "unassigned")}</b></span>
          </div>`;
        list.appendChild(card);
      });
    } catch (err) {
      list.innerHTML = `<p class="hint">Couldn't load tickets: ${escapeHtml(err.message)}</p>`;
    }
  }
  el("refreshTickets").addEventListener("click", loadTickets);

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
  }

  function escapeAttr(s) {
    return escapeHtml(s);
  }

  // ============================================================
  // Admin — FAQs
  // ============================================================

  async function loadFaqs(category) {
    const list = el("faqList");
    list.innerHTML = '<p class="hint">Loading…</p>';
    try {
      const query = category ? `?category=${encodeURIComponent(category)}` : "";
      const data = await api(`/show-faq${query}`);
      const faqs = Array.isArray(data) ? data : data.faqs || [];
      if (!faqs.length) {
        list.innerHTML = '<p class="hint">No FAQs yet.</p>';
        return;
      }
      list.innerHTML = "";
      faqs.forEach((f) => {
        const card = document.createElement("div");
        card.className = "faq-card";
        card.innerHTML = `
          <div class="faq-view" data-id="${f.id}">
            <div class="faq-card-cat">${escapeHtml(f.category || "uncategorized")}</div>
            <div class="faq-card-q">${escapeHtml(f.question)}</div>
            <div class="faq-card-a">${escapeHtml(f.answer)}</div>
            <div class="faq-card-actions">
              <button data-act="edit" data-id="${f.id}">Edit</button>
              <button data-act="delete" data-id="${f.id}">Delete</button>
            </div>
          </div>
          <form class="inline-form faq-edit-form" data-id="${f.id}" hidden style="margin-top:8px;">
            <input type="text" name="question" value="${escapeAttr(f.question)}" required />
            <input type="text" name="answer" value="${escapeAttr(f.answer)}" required />
            <input type="text" name="category" value="${escapeAttr(f.category || "")}" required />
            <button type="submit" class="primary-btn">Save</button>
            <button type="button" class="ghost-btn" data-act="cancel-edit">Cancel</button>
          </form>`;
        list.appendChild(card);
      });
      list.querySelectorAll('[data-act="delete"]').forEach((btn) => {
        btn.addEventListener("click", async () => {
          try {
            await api(`/delete-faq/${btn.dataset.id}`, { method: "DELETE" });
            showToast("FAQ deleted", "ok");
            loadFaqs();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
      list.querySelectorAll('[data-act="edit"]').forEach((btn) => {
        btn.addEventListener("click", () => {
          const card = btn.closest(".faq-card");
          card.querySelector(".faq-view").hidden = true;
          card.querySelector(".faq-edit-form").hidden = false;
        });
      });
      list.querySelectorAll('[data-act="cancel-edit"]').forEach((btn) => {
        btn.addEventListener("click", () => {
          const card = btn.closest(".faq-card");
          card.querySelector(".faq-view").hidden = false;
          card.querySelector(".faq-edit-form").hidden = true;
        });
      });
      list.querySelectorAll(".faq-edit-form").forEach((form) => {
        form.addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(form);
          try {
            await api(`/update-faq/${form.dataset.id}`, {
              method: "PUT",
              body: {
                question: fd.get("question"),
                answer: fd.get("answer"),
                category: fd.get("category"),
              },
            });
            showToast("FAQ updated", "ok");
            loadFaqs();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      });
    } catch (err) {
      list.innerHTML = `<p class="hint">Couldn't load FAQs: ${escapeHtml(err.message)}</p>`;
    }
  }
  el("refreshFaqs").addEventListener("click", () => loadFaqs(el("faqCategoryFilter").value.trim()));
  el("applyFaqFilter").addEventListener("click", () => loadFaqs(el("faqCategoryFilter").value.trim()));
  el("clearFaqFilter").addEventListener("click", () => {
    el("faqCategoryFilter").value = "";
    loadFaqs();
  });

  el("faqForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    setMsg("faqMsg", "Saving…");
    try {
      await api("/faqs", {
        method: "POST",
        body: {
          question: el("faqQuestion").value,
          answer: el("faqAnswer").value,
          category: el("faqCategory").value,
        },
      });
      setMsg("faqMsg", "FAQ added.", "ok");
      e.target.reset();
      loadFaqs();
    } catch (err) {
      setMsg("faqMsg", err.message, "error");
    }
  });

  // ============================================================
  // Admin — Knowledge base upload
  // ============================================================

  const uploadedFiles = [];

  function renderKbFileList() {
    const list = el("kbFileList");
    if (!uploadedFiles.length) {
      list.innerHTML = "";
      return;
    }
    list.innerHTML = "";
    uploadedFiles.forEach((f) => {
      const card = document.createElement("div");
      card.className = "faq-card";
      card.innerHTML = `
        <div class="faq-card-cat">${escapeHtml(f.file_type || "file")}</div>
        <div class="faq-card-q">${escapeHtml(f.file_name)}</div>
        <div class="faq-card-a">Uploaded this session</div>`;
      list.appendChild(card);
    });
  }

  el("kbForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const file = el("kbFile").files[0];
    if (!file) return;
    setMsg("kbMsg", "Uploading…");
    const form = new FormData();
    form.append("file", file);
    try {
      const data = await api("/admin-upload", { method: "POST", isForm: true, body: form });
      setMsg("kbMsg", `"${file.name}" uploaded and queued for embedding.`, "ok");
      uploadedFiles.unshift({
        file_name: data.file_name || file.name,
        file_type: file.name.split(".").pop(),
      });
      renderKbFileList();
      e.target.reset();
    } catch (err) {
      setMsg("kbMsg", err.message, "error");
    }
  });

  // ============================================================
  // Admin — Create agent
  // ============================================================

  el("agentForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    setMsg("agentMsg", "Creating…");
    try {
      await api("/admin/create-agent", {
        method: "POST",
        body: {
          name: el("agentName").value,
          email: el("agentEmail").value,
          password: el("agentPassword").value,
          confirm_password: el("agentConfirmPassword").value,
        },
      });
      setMsg("agentMsg", "Agent created.", "ok");
      e.target.reset();
    } catch (err) {
      setMsg("agentMsg", err.message, "error");
    }
  });

})();
