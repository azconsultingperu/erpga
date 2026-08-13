const API = "/api";

function authHeaders() {
  const tenant = localStorage.getItem("ec-tenant") || "demo";
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${localStorage.getItem("ec-access")}`,
    "X-Tenant-Subdomain": tenant,
  };
}

async function apiGet(path) {
  const res = await fetch(`${API}${path}`, { headers: authHeaders() });
  if (res.status === 401) { window.location.href = "login.html"; throw new Error("no-auth"); }
  return res.json();
}

function protect() {
  if (!localStorage.getItem("ec-access")) window.location.href = "login.html";
}
protect();

/* Cierre de sesión */
document.getElementById("logoutBtn").addEventListener("click", async () => {
  const confirmed = await Swal.fire({
    title: "¿Cerrar sesión?",
    text: "Se finalizará tu sesión en EduCore.",
    icon: "question",
    showCancelButton: true,
    confirmButtonText: "Sí, salir",
    cancelButtonText: "Cancelar",
    confirmButtonColor: "#dc3545",
    cancelButtonColor: "#6c757d",
  });
  if (!confirmed.isConfirmed) return;
  try {
    const refreshToken = localStorage.getItem("ec-refresh");
    if (refreshToken) {
      await fetch(`${API}/auth/logout`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({ refresh_token: refreshToken }),
      });
    }
  } catch (_) { /* revocación best-effort; se limpia igualmente */ }
  localStorage.removeItem("ec-access");
  localStorage.removeItem("ec-refresh");
  localStorage.removeItem("ec-tenant");
  window.location.href = "login.html";
});

/* Tema */
const savedTheme = localStorage.getItem("ec-theme") || "light";
document.documentElement.setAttribute("data-theme", savedTheme);
document.getElementById("themeToggle").addEventListener("click", () => {
  const current = document.documentElement.getAttribute("data-theme");
  const next = current === "light" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", next);
  localStorage.setItem("ec-theme", next);
  document.querySelector("#themeToggle i").className = next === "light" ? "fa-solid fa-moon" : "fa-solid fa-sun";
});

/* Sidebar */
document.getElementById("toggleSidebar").addEventListener("click", () => {
  document.getElementById("app").classList.toggle("sidebar-collapsed");
});

/* Navegación entre vistas (placeholder para módulos futuros) */
const labels = {
  dashboard: "Panel", admission: "Admisión", enrollment: "Matrículas", academic: "Académico",
  evaluation: "Evaluaciones", attendance: "Asistencia", treasury: "Tesorería", library: "Biblioteca",
  reports: "Reportes", communication: "Comunicación", people: "Personas", config: "Configuración",
  security: "Seguridad",
};
const realViews = new Set(["dashboard", "security"]);
document.querySelectorAll("#nav a").forEach((a) => {
  a.addEventListener("click", (e) => {
    e.preventDefault();
    document.querySelectorAll("#nav a").forEach((x) => x.classList.remove("active"));
    a.classList.add("active");
    const view = a.dataset.view;
    document.getElementById("crumb").textContent = labels[view] || view;
    const isDash = view === "dashboard";
    document.getElementById("view-dashboard").style.display = isDash ? "block" : "none";
    document.getElementById("view-security").style.display = view === "security" ? "block" : "none";
    document.getElementById("view-placeholder").style.display = (isDash || realViews.has(view)) ? "none" : "block";
    if (!isDash && !realViews.has(view)) document.getElementById("ph-title").textContent = labels[view];
    if (view === "security") loadSecurity();
  });
});

/* Perfil */
async function loadProfile() {
  try {
    const data = await apiGet("/users/me");
    const u = data.data;
    document.getElementById("userName").textContent = u.full_name;
    document.getElementById("userRole").textContent = (u.roles[0] || "invitado").toUpperCase();
    document.getElementById("avatar").textContent = u.full_name.charAt(0).toUpperCase();
  } catch (_) {}
}

/* Panel: datos reales desde la API */
async function fkLabel(api, id) {
  if (!id) return "—";
  try {
    const resp = await apiGet(`/${api}`);
    const row = (resp.data || []).find((r) => r.id === id);
    if (row) return row.codigo_matricula || row.nombre || row.titulo || `#${id}`;
  } catch (_) {}
  return `#${id}`;
}

async function loadDashboard() {
  let d;
  try {
    const resp = await apiGet("/reports/dashboard");
    d = resp.data;
  } catch (e) { return; }

  const k = d.kpis;
  const kpis = [
    { label: "Pensiones vencidas", value: String(k.pensiones_vencidas), icon: "fa-triangle-exclamation", tone: "amber" },
    { label: "Libros prestados", value: String(k.libros_prestados), icon: "fa-book", tone: "blue" },
    { label: "Promedio general", value: k.promedio_general.toFixed(2), icon: "fa-graduation-cap", tone: "green" },
    { label: "Asistencia", value: `${k.porcentaje_asistencia}%`, icon: "fa-calendar-check", tone: "purple" },
  ];
  document.getElementById("kpis").innerHTML = kpis.map((x) => `
    <div class="ec-card ec-kpi animate__animated animate__fadeInUp">
      <div class="ic ${x.tone}"><i class="fa-solid ${x.icon}"></i></div>
      <div class="label">${x.label}</div>
      <div class="value">${x.value}</div>
    </div>`).join("");

  const css = getComputedStyle(document.documentElement);
  const grid = css.getPropertyValue("--ec-border");
  const txt = css.getPropertyValue("--ec-text-muted");

  new Chart(document.getElementById("chartEnrollments"), {
    type: "line",
    data: {
      labels: d.pagos_ultimos_6_meses.map((p) => p.mes),
      datasets: [{ label: "Recaudación", data: d.pagos_ultimos_6_meses.map((p) => p.total),
        borderColor: "#0d6efd", backgroundColor: "rgba(13,110,253,.15)", fill: true, tension: .4 }],
    },
    options: { plugins: { legend: { display: false } }, scales: { x: { ticks: { color: txt } }, y: { ticks: { color: txt }, grid: { color: grid } } } },
  });

  const estadoColores = { pendiente: "#ffc107", pagado: "#198754", moroso: "#dc3545" };
  const estadoKeys = Object.keys(d.estado_pensiones);
  new Chart(document.getElementById("chartCareers"), {
    type: "doughnut",
    data: {
      labels: estadoKeys,
      datasets: [{ data: estadoKeys.map((key) => d.estado_pensiones[key]),
        backgroundColor: estadoKeys.map((key) => estadoColores[key] || "#0dcaf0") }],
    },
    options: { plugins: { legend: { position: "bottom", labels: { color: txt } } } },
  });

  new Chart(document.getElementById("chartFinance"), {
    type: "bar",
    data: {
      labels: d.promedio_por_seccion.map((s) => s.seccion),
      datasets: [{ label: "Promedio", data: d.promedio_por_seccion.map((s) => s.promedio), backgroundColor: "#0d6efd" }],
    },
    options: { plugins: { legend: { display: false } }, scales: { x: { ticks: { color: txt } }, y: { ticks: { color: txt }, max: 20, grid: { color: grid } } } },
  });

  const tbody = document.getElementById("movements");
  tbody.innerHTML = "";
  for (const mv of d.movimientos_recientes) {
    const est = await fkLabel("people/estudiantes", mv.estudiante_id);
    const conc = await fkLabel("treasury/conceptos", mv.concepto_id);
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${est}</td><td>${conc}</td><td>S/ ${mv.monto}</td><td><span class="ec-pill pill-green">Pagado</span></td>`;
    tbody.appendChild(tr);
  }
}

loadProfile();
loadDashboard();

/* Vista Seguridad: gestión de 2FA (TOTP) */
const mfa = {
  status: document.getElementById("mfaStatus"),
  panel: document.getElementById("mfaPanel"),
  secretEl: document.getElementById("mfaSecret"),
  codeEl: document.getElementById("mfaCode"),
};

async function loadSecurity() {
  try {
    const data = await apiGet("/users/me");
    const u = data.data;
    const enabled = !!u.mfa_enabled;
    mfa.status.textContent = enabled
      ? "Estado: activo. El inicio de sesión exige tu código de autenticador."
      : "Estado: inactivo. Te recomendamos activarlo.";
    const btn = document.getElementById("mfaSetupBtn");
    btn.style.display = "inline-flex";
    btn.textContent = enabled ? "Regenerar secreto" : "Configurar 2FA";
    btn.onclick = setupMfa;
    mfa.panel.style.display = "none";
  } catch (_) {}
  loadSessions();
  loadAudit();
}

async function loadSessions() {
  const list = document.getElementById("sessionsList");
  try {
    const res = await fetch(`${API}/auth/sessions`, { headers: authHeaders() });
    if (res.status === 401) { window.location.href = "login.html"; throw new Error("no-auth"); }
    const data = await res.json();
    const sessions = Array.isArray(data.data) ? data.data : [];
    if (!sessions.length) {
      list.innerHTML = '<div style="color:var(--ec-text-muted);font-size:12.5px;">No hay sesiones activas.</div>';
      return;
    }
    list.innerHTML = sessions.map((s) => {
      const at = s.login_at ? new Date(s.login_at).toLocaleString() : "—";
      const ua = (s.ua || "").slice(0, 42);
      return `<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 12px;border:1px solid var(--ec-border);border-radius:9px;background:var(--ec-bg);">
        <div style="font-size:12px;line-height:1.5;">
          <div><i class="fa-solid fa-desktop" style="margin-right:6px;color:var(--ec-text-muted);"></i>${ua || "Dispositivo"}</div>
          <div style="color:var(--ec-text-muted);font-size:11px;">${at} · IP ${s.ip || "—"}</div>
        </div>
        <button class="ec-btn" data-jti="${s.jti}" style="width:auto;height:30px;padding:0 12px;background:#6c757d;">Revocar</button>
      </div>`;
    }).join("");
    list.querySelectorAll("button[data-jti]").forEach((b) => {
      b.addEventListener("click", async () => {
        try {
          const res = await fetch(`${API}/auth/sessions/${b.dataset.jti}`, { method: "DELETE", headers: authHeaders() });
          if (!res.ok) throw new Error("No se pudo revocar");
          loadSessions();
        } catch (err) {
          Swal.fire({ icon: "error", title: "Error", text: err.message });
        }
      });
    });
  } catch (_) {}
}

async function setupMfa() {
  try {
    const res = await fetch(`${API}/auth/mfa/setup`, { method: "POST", headers: authHeaders() });
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || "Error");
    mfa.secretEl.textContent = data.data.secret;
    mfa.panel.style.display = "block";
    mfa.codeEl.value = "";
    mfa.codeEl.focus();
    Swal.fire({ icon: "info", title: "Secreto generado", text: "Escanea el código en tu app autenticadora y confirma con un código de 6 dígitos." });
  } catch (err) {
    Swal.fire({ icon: "error", title: "Error", text: err.message });
  }
}

document.getElementById("mfaConfirmBtn").addEventListener("click", async () => {
  const code = mfa.codeEl.value.trim();
  if (code.length !== 6) return Swal.fire({ icon: "warning", title: "Código inválido", text: "Ingresa los 6 dígitos." });
  try {
    const res = await fetch(`${API}/auth/mfa/enable`, {
      method: "POST", headers: authHeaders(), body: JSON.stringify({ code }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || "Error");
    mfa.panel.style.display = "none";
    await loadSecurity();
    Swal.fire({ icon: "success", title: "2FA activado", text: "Tu cuenta ahora exige verificación en dos pasos." });
  } catch (err) {
    Swal.fire({ icon: "error", title: "Error", text: err.message });
  }
});

document.getElementById("mfaCancelBtn").addEventListener("click", () => {
  mfa.panel.style.display = "none";
});

document.getElementById("secLogoutBtn").addEventListener("click", () => {
  document.getElementById("logoutBtn").click();
});

function refreshJti() {
  const rt = localStorage.getItem("ec-refresh");
  if (!rt) return "";
  try {
    const payload = JSON.parse(atob(rt.split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    return payload.jti || "";
  } catch (_) { return ""; }
}

document.getElementById("secRevokeOthersBtn").addEventListener("click", async () => {
  const keep_jti = refreshJti();
  const confirmed = await Swal.fire({
    title: "¿Cerrar otras sesiones?",
    text: "Se revocarán todas las sesiones salvo este navegador.",
    icon: "warning",
    showCancelButton: true,
    confirmButtonText: "Sí, cerrar",
    cancelButtonText: "Cancelar",
    confirmButtonColor: "#dc3545",
    cancelButtonColor: "#6c757d",
  });
  if (!confirmed.isConfirmed) return;
  try {
    const res = await fetch(`${API}/auth/sessions/revoke-others`, {
      method: "POST",
      headers: authHeaders(),
      body: JSON.stringify({ keep_jti }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || "Error");
    loadSessions();
    Swal.fire({ icon: "success", title: "Sesiones cerradas", text: "Las otras sesiones fueron revocadas." });
  } catch (err) {
    Swal.fire({ icon: "error", title: "Error", text: err.message });
  }
});

const auditState = { page: 1, pageSize: 25 };

async function loadAudit() {
  const body = document.getElementById("auditBody");
  const empty = document.getElementById("auditEmpty");
  const params = new URLSearchParams({ page: auditState.page, page_size: auditState.pageSize });
  const q = document.getElementById("auditQ").value.trim();
  const action = document.getElementById("auditAction").value.trim();
  const entity = document.getElementById("auditEntity").value.trim();
  const from = document.getElementById("auditFrom").value;
  const to = document.getElementById("auditTo").value;
  if (q) params.set("q", q);
  if (action) params.set("action", action);
  if (entity) params.set("entity", entity);
  if (from) params.set("fecha_desde", from);
  if (to) params.set("fecha_hasta", to);
  try {
    const res = await fetch(`${API}/audit?${params}`, { headers: authHeaders() });
    if (res.status === 401) { window.location.href = "login.html"; throw new Error("no-auth"); }
    const payload = await res.json();
    if (!res.ok) throw new Error(payload.message || "Error");
    const rows = payload.data || [];
    empty.style.display = rows.length ? "none" : "block";
    body.innerHTML = rows.map((e) => {
      const at = e.created_at ? new Date(e.created_at).toLocaleString() : "—";
      const meta = e.metadata || {};
      const detail = meta.campos
        ? `Campos: ${meta.campos.join(", ")}`
        : meta.username
          ? `Usuario: ${meta.username}`
          : meta.jti
            ? `jti: ${meta.jti}`
            : meta.revoked != null
              ? `Revocadas: ${meta.revoked}`
              : e.entity_id != null
                ? `Id: ${e.entity_id}`
                : "—";
      return `<tr>
        <td style="white-space:nowrap;">${at}</td>
        <td>${e.user_id != null ? `#${e.user_id}` : "—"}</td>
        <td><code style="font-size:11.5px;">${e.action}</code></td>
        <td>${e.entity || "—"}</td>
        <td>${e.ip_address || "—"}</td>
        <td style="color:var(--ec-text-muted);font-size:12px;">${detail}</td>
      </tr>`;
    }).join("");
    const meta = payload.meta;
    document.getElementById("auditMeta").textContent = meta
      ? `${meta.total} registro(s) · página ${meta.page} de ${Math.max(meta.pages, 1)}`
      : `${rows.length} registro(s)`;
    document.getElementById("auditPrev").disabled = !meta || meta.page <= 1;
    document.getElementById("auditNext").disabled = !meta || meta.page >= meta.pages;
  } catch (_) {}
}

async function downloadAudit(format) {
  const params = new URLSearchParams({ format });
  const q = document.getElementById("auditQ").value.trim();
  const action = document.getElementById("auditAction").value.trim();
  const entity = document.getElementById("auditEntity").value.trim();
  const from = document.getElementById("auditFrom").value;
  const to = document.getElementById("auditTo").value;
  if (q) params.set("q", q);
  if (action) params.set("action", action);
  if (entity) params.set("entity", entity);
  if (from) params.set("fecha_desde", from);
  if (to) params.set("fecha_hasta", to);
  try {
    const res = await fetch(`${API}/audit/export?${params}`, { headers: authHeaders() });
    if (res.status === 401) { window.location.href = "login.html"; throw new Error("no-auth"); }
    if (!res.ok) throw new Error("No se pudo exportar");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = format === "json" ? "auditoria.json" : "auditoria.csv";
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  } catch (err) {
    Swal.fire({ icon: "error", title: "Error", text: err.message });
  }
}

function initAudit() {
  document.getElementById("auditFilterBtn").addEventListener("click", () => { auditState.page = 1; loadAudit(); });
  document.getElementById("auditClearBtn").addEventListener("click", () => {
    ["auditQ", "auditAction", "auditEntity", "auditFrom", "auditTo"].forEach((id) => {
      document.getElementById(id).value = "";
    });
    auditState.page = 1;
    loadAudit();
  });
  document.getElementById("auditPrev").addEventListener("click", () => { if (auditState.page > 1) { auditState.page -= 1; loadAudit(); } });
  document.getElementById("auditNext").addEventListener("click", () => { auditState.page += 1; loadAudit(); });
  document.getElementById("auditExportCsv").addEventListener("click", () => downloadAudit("csv"));
  document.getElementById("auditExportJson").addEventListener("click", () => downloadAudit("json"));
}

initAudit();
