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
document.querySelectorAll("#nav a").forEach((a) => {
  a.addEventListener("click", (e) => {
    e.preventDefault();
    document.querySelectorAll("#nav a").forEach((x) => x.classList.remove("active"));
    a.classList.add("active");
    const view = a.dataset.view;
    document.getElementById("crumb").textContent = labels[view] || view;
    const isDash = view === "dashboard";
    document.getElementById("view-dashboard").style.display = isDash ? "block" : "none";
    document.getElementById("view-placeholder").style.display = isDash ? "none" : "block";
    if (!isDash) document.getElementById("ph-title").textContent = labels[view];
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
