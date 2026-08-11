const API = "/api";

function authHeaders() {
  return {
    "Content-Type": "application/json",
    Authorization: `Bearer ${localStorage.getItem("ec-access")}`,
    "X-Tenant-Subdomain": localStorage.getItem("ec-tenant") || "demo",
  };
}
async function api(method, path, body) {
  const res = await fetch(`${API}${path}`, {
    method, headers: authHeaders(),
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 401) { window.location.href = "login.html"; throw new Error("no-auth"); }
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Error");
  return data;
}

/* Metadatos de entidades (columnas de tabla + campos de formulario) */
const ENTITIES = {
  sedes: {
    label: "Sedes", endpoint: "sedes",
    columns: ["codigo", "nombre", "direccion", "telefono", "is_active"],
    fields: [
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "direccion", label: "Dirección", type: "text" },
      { name: "telefono", label: "Teléfono", type: "text" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  carreras: {
    label: "Carreras", endpoint: "carreras",
    columns: ["codigo", "nombre", "nivel", "duracion_ciclos", "is_active"],
    fields: [
      { name: "sede_id", label: "ID Sede (opcional)", type: "number", hint: "Ver /config/sedes" },
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "nivel", label: "Nivel", type: "text", default: "Técnica" },
      { name: "duracion_ciclos", label: "Duración (ciclos)", type: "number", default: 6 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  especialidades: {
    label: "Especialidades", endpoint: "especialidades",
    columns: ["codigo", "nombre", "carrera_id", "is_active"],
    fields: [
      { name: "carrera_id", label: "ID Carrera", type: "number", required: true },
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  programas: {
    label: "Programas", endpoint: "programas",
    columns: ["codigo", "nombre", "carrera_id", "is_active"],
    fields: [
      { name: "carrera_id", label: "ID Carrera", type: "number", required: true },
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  periodos: {
    label: "Periodos", endpoint: "periodos",
    columns: ["nombre", "fecha_inicio", "fecha_fin", "estado", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre (ej. 2025)", type: "text", required: true },
      { name: "fecha_inicio", label: "Fecha inicio", type: "date", required: true },
      { name: "fecha_fin", label: "Fecha fin", type: "date", required: true },
      { name: "estado", label: "Estado", type: "text", default: "activo" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  semestres: {
    label: "Semestres", endpoint: "semestres",
    columns: ["nombre", "periodo_id", "fecha_inicio", "fecha_fin", "is_active"],
    fields: [
      { name: "periodo_id", label: "ID Periodo", type: "number", required: true },
      { name: "nombre", label: "Nombre (ej. I)", type: "text", required: true },
      { name: "fecha_inicio", label: "Fecha inicio", type: "date", required: true },
      { name: "fecha_fin", label: "Fecha fin", type: "date", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  ciclos: {
    label: "Ciclos", endpoint: "ciclos",
    columns: ["numero", "nombre", "is_active"],
    fields: [
      { name: "numero", label: "Número", type: "number", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  aulas: {
    label: "Aulas", endpoint: "aulas",
    columns: ["nombre", "capacidad", "tipo", "sede_id", "is_active"],
    fields: [
      { name: "sede_id", label: "ID Sede (opcional)", type: "number" },
      { name: "nombre", label: "Nombre (ej. A-101)", type: "text", required: true },
      { name: "capacidad", label: "Capacidad", type: "number", default: 30 },
      { name: "tipo", label: "Tipo", type: "text", default: "aula" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  turnos: {
    label: "Turnos", endpoint: "turnos",
    columns: ["nombre", "hora_inicio", "hora_fin", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "hora_inicio", label: "Hora inicio", type: "time", required: true },
      { name: "hora_fin", label: "Hora fin", type: "time", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  modalidades: {
    label: "Modalidades", endpoint: "modalidades",
    columns: ["nombre", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  "tipos-matricula": {
    label: "Tipos de matrícula", endpoint: "tipos-matricula",
    columns: ["nombre", "descripcion", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "descripcion", label: "Descripción", type: "text" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  parametros: {
    label: "Parámetros", endpoint: "parametros",
    columns: ["clave", "valor", "descripcion"],
    fields: [
      { name: "clave", label: "Clave", type: "text", required: true },
      { name: "valor", label: "Valor", type: "text" },
      { name: "descripcion", label: "Descripción", type: "text" },
    ],
  },
};

let current = "sedes";
let editingId = null;

/* Tema */
const saved = localStorage.getItem("ec-theme") || "light";
document.documentElement.setAttribute("data-theme", saved);
document.getElementById("themeToggle").onclick = () => {
  const n = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
  document.documentElement.setAttribute("data-theme", n);
  localStorage.setItem("ec-theme", n);
};

/* Tabs */
const tabsEl = document.getElementById("tabs");
Object.entries(ENTITIES).forEach(([key, e]) => {
  const b = document.createElement("button");
  b.className = "ec-btn";
  b.style.width = "auto";
  b.textContent = e.label;
  b.onclick = () => selectEntity(key);
  b.dataset.key = key;
  tabsEl.appendChild(b);
});

function selectEntity(key) {
  current = key;
  editingId = null;
  [...tabsEl.children].forEach((c) => (c.style.background = c.dataset.key === key ? "var(--ec-primary)" : ""));
  const e = ENTITIES[key];
  document.getElementById("entityTitle").textContent = e.label;
  loadTable();
}

async function loadTable() {
  const e = ENTITIES[current];
  try {
    const data = await api("GET", `/config/${e.endpoint}`);
    const rows = data.data || [];
    const thead = document.querySelector("#table thead");
    thead.innerHTML = "<tr>" + e.columns.map((c) => `<th>${c}</th>`).join("") + "<th>Acciones</th></tr>";
    const tbody = document.querySelector("#table tbody");
    tbody.innerHTML = rows.map((r) => {
      const cells = e.columns.map((c) => {
        let v = r[c];
        if (typeof v === "boolean") v = v ? "✅" : "❌";
        return `<td>${v ?? ""}</td>`;
      }).join("");
      return `<tr><td style="display:none">${r.id}</td>${cells}
        <td><button class="ec-icon-btn" onclick="editItem(${r.id})"><i class="fa-solid fa-pen"></i></button>
        <button class="ec-icon-btn" onclick="deleteItem(${r.id})"><i class="fa-solid fa-trash"></i></button></td></tr>`;
    }).join("");
  } catch (err) {
    Swal.fire("Error", err.message, "error");
  }
}

/* Modal */
const modal = document.getElementById("modal");
const form = document.getElementById("form");
document.getElementById("newBtn").onclick = () => openModal(null);
document.getElementById("cancelBtn").onclick = () => (modal.style.display = "none");

function openModal(id) {
  editingId = id;
  const e = ENTITIES[current];
  document.getElementById("modalTitle").textContent = (id ? "Editar" : "Nuevo") + " · " + e.label;
  form.innerHTML = e.fields.map((f) => {
    const val = f.default ?? "";
    const req = f.required ? "required" : "";
    if (f.type === "checkbox") {
      return `<div class="ec-field"><label>${f.label}</label>
        <input type="checkbox" id="f_${f.name}" ${f.default ? "checked" : ""}></div>`;
    }
    return `<div class="ec-field"><label>${f.label}${f.hint ? ` <small>(${f.hint})</small>` : ""}</label>
      <input class="ec-input" id="f_${f.name}" type="${f.type}" value="${val}" ${req}></div>`;
  }).join("");
  document.getElementById("formError").textContent = "";
  modal.style.display = "flex";
}

document.getElementById("saveBtn").onclick = async () => {
  const e = ENTITIES[current];
  const body = {};
  for (const f of e.fields) {
    const el = document.getElementById(`f_${f.name}`);
    if (f.type === "checkbox") body[f.name] = el.checked;
    else if (el.value !== "") {
      body[f.name] = f.type === "number" ? Number(el.value) : el.value;
    }
  }
  try {
    if (editingId) await api("PUT", `/config/${e.endpoint}/${editingId}`, body);
    else await api("POST", `/config/${e.endpoint}`, body);
    modal.style.display = "none";
    loadTable();
    Swal.fire("OK", "Guardado correctamente", "success");
  } catch (err) {
    document.getElementById("formError").textContent = err.message;
  }
};

window.editItem = async (id) => {
  const e = ENTITIES[current];
  const data = await api("GET", `/config/${e.endpoint}/${id}`);
  const item = data.data;
  openModal(id);
  for (const f of e.fields) {
    const el = document.getElementById(`f_${f.name}`);
    if (!el) continue;
    if (f.type === "checkbox") el.checked = !!item[f.name];
    else el.value = item[f.name] ?? "";
  }
};

window.deleteItem = async (id) => {
  const e = ENTITIES[current];
  const r = await Swal.fire({ title: "¿Eliminar?", icon: "warning", showCancelButton: true, confirmButtonText: "Sí" });
  if (!r.isConfirmed) return;
  try {
    await api("DELETE", `/config/${e.endpoint}/${id}`);
    loadTable();
  } catch (err) { Swal.fire("Error", err.message, "error"); }
};

selectEntity("sedes");
