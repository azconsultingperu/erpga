/* Motor CRUD genérico reutilizable para el frontend EduCore ERP.
   Inicializado por cada página con su mapa de entidades. */
function initCrud(ENTITIES, initial) {
  const API = "/api";
  const authHeaders = () => ({
    "Content-Type": "application/json",
    Authorization: `Bearer ${localStorage.getItem("ec-access")}`,
    "X-Tenant-Subdomain": localStorage.getItem("ec-tenant") || "demo",
  });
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

  // Expone la función de API para que los scripts de página invoquen
  // los endpoints de cálculo de dominio con los headers de auth/tenant.
  window.ecRequest = api;
  window.ecReload = loadTable;

  // Caché de listas FK (api -> {id: etiqueta}) para resolver nombres en tablas.
  const fkCache = (window.__fkCache = window.__fkCache || {});
  function ensureFk(api, labelField) {
    if (fkCache[api]) return Promise.resolve(fkCache[api]);
    return window.ecRequest("GET", `/${api}`)
      .then((d) => {
        const map = {};
        (d.data || []).forEach((r) => { map[r.id] = r[labelField] ?? r.id; });
        fkCache[api] = map;
        return map;
      })
      .catch(() => { fkCache[api] = {}; return {}; });
  }
  function labelOf(api, id) {
    const m = fkCache[api];
    return m ? (m[id] ?? id) : id;
  }
  window.ecEnsureFk = ensureFk;
  window.ecFkLabel = labelOf;
  window.ecRowAction = (name, id) => {
    const h = (window.__rowActions || {})[name];
    if (h) h(id);
  };

  window.ecSort = (col) => {
    if (currentSort === col) currentOrder = currentOrder === "asc" ? "desc" : "asc";
    else { currentSort = col; currentOrder = "asc"; }
    currentPage = 1;
    loadTable();
  };
  window.ecToolbar = (name) => {
    const h = (window.__toolbar || {})[name];
    if (h) h();
  };

  let current = initial;
  let editingId = null;
  let currentQuery = "";
  let currentSort = "";
  let currentOrder = "asc";
  let currentPage = 1;
  let currentPageSize = 20;

  const saved = localStorage.getItem("ec-theme") || "light";
  document.documentElement.setAttribute("data-theme", saved);
  document.getElementById("themeToggle").onclick = () => {
    const n = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", n);
    localStorage.setItem("ec-theme", n);
  };

  const tabsEl = document.getElementById("tabs");
  Object.entries(ENTITIES).forEach(([key, e]) => {
    const b = document.createElement("button");
    b.className = "ec-btn"; b.style.width = "auto"; b.textContent = e.label;
    b.onclick = () => selectEntity(key); b.dataset.key = key;
    tabsEl.appendChild(b);
  });

  function selectEntity(key) {
    current = key; editingId = null;
    [...tabsEl.children].forEach((c) => (c.style.background = c.dataset.key === key ? "var(--ec-primary)" : ""));
    document.getElementById("entityTitle").textContent = ENTITIES[key].label;
    const tb = document.getElementById("entityToolbar");
    if (tb) {
      tb.innerHTML = "";
      (e.toolbar || []).forEach((a) => {
        const b = document.createElement("button");
        b.className = "ec-btn"; b.style.width = "auto"; b.style.padding = "8px 14px";
        b.innerHTML = `<i class="${a.icon}"></i> ${a.label}`;
        b.onclick = () => window.ecToolbar(a.name);
        tb.appendChild(b);
      });
      const expCsv = document.createElement("button");
      expCsv.className = "ec-btn"; expCsv.style.width = "auto"; expCsv.style.padding = "8px 14px";
      expCsv.innerHTML = `<i class="fa-solid fa-file-csv"></i> Exportar CSV`;
      expCsv.onclick = () => ecExport("csv");
      tb.appendChild(expCsv);
      const expJson = document.createElement("button");
      expJson.className = "ec-btn"; expJson.style.width = "auto"; expJson.style.padding = "8px 14px";
      expJson.innerHTML = `<i class="fa-solid fa-file-code"></i> Exportar JSON`;
      expJson.onclick = () => ecExport("json");
      tb.appendChild(expJson);

      const search = document.createElement("input");
      search.className = "ec-input";
      search.placeholder = "Buscar…";
      search.style.width = "220px";
      search.style.marginLeft = "auto";
      search.oninput = (ev) => { currentQuery = ev.target.value.trim(); currentPage = 1; loadTable(); };
      tb.appendChild(search);
    }
    loadTable();
  }

  async function ecExport(format) {
    const e = ENTITIES[current];
    try {
      const res = await fetch(`${API}/${e.api}/export?format=${format}`, { headers: authHeaders() });
      if (res.status === 401) { window.location.href = "login.html"; return; }
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        Swal.fire("Error", d.message || "No autorizado para exportar", "error");
        return;
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${e.api.replace(/\//g, "_")}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  }

  async function loadTable() {
    const e = ENTITIES[current];
    const fkFields = (e.fields || []).filter((f) => f.type === "fkey");
    try {
      const params = [];
      if (currentQuery) params.push(`q=${encodeURIComponent(currentQuery)}`);
      if (currentSort) params.push(`sort=${encodeURIComponent(currentSort)}&order=${currentOrder}`);
      params.push(`page=${currentPage}&page_size=${currentPageSize}`);
      const qs = params.length ? `?${params.join("&")}` : "";
      const data = await api("GET", `/${e.api}${qs}`);
      const rows = data.data || [];
      if (fkFields.length) {
        await Promise.all(fkFields.map((f) => ensureFk(f.api, f.labelField)));
      }
      const fkByCol = {};
      fkFields.forEach((f) => { fkByCol[f.name] = f.api; });
      document.querySelector("#table thead").innerHTML =
        "<tr>" + e.columns.map((c) =>
          `<th style="cursor:pointer;user-select:none" onclick="ecSort('${c}')">${c}` +
          (currentSort === c ? (currentOrder === "asc" ? " ▲" : " ▼") : "") + "</th>"
        ).join("") + "<th>Acciones</th></tr>";
      document.querySelector("#table tbody").innerHTML = rows.map((r) => {
        const cells = e.columns.map((c) => {
          let v = r[c];
          if (fkByCol[c] !== undefined) v = labelOf(fkByCol[c], r[c]);
          if (typeof v === "boolean") v = v ? "✅" : "❌";
          return `<td>${v ?? ""}</td>`;
        }).join("");
        const rowActions = (e.rowActions || []).map(
          (a) => `<button class="ec-icon-btn" title="${a.label}" onclick="ecRowAction('${a.name}',${r.id})"><i class="${a.icon}"></i></button>`
        ).join("");
        return `<tr><td style="display:none">${r.id}</td>${cells}
          <td><button class="ec-icon-btn" onclick="editItem(${r.id})"><i class="fa-solid fa-pen"></i></button>
          <button class="ec-icon-btn" onclick="deleteItem(${r.id})"><i class="fa-solid fa-trash"></i></button>${rowActions}</td></tr>`;
      }).join("");

      const card = document.querySelector("#table").closest(".ec-card");
      let pager = document.getElementById("ec-pager");
      if (!pager) {
        pager = document.createElement("div");
        pager.id = "ec-pager";
        pager.style.cssText = "display:flex;gap:8px;align-items:center;margin-top:10px;justify-content:flex-end;";
        card.appendChild(pager);
      }
      if (data.meta) {
        const { page, pages, total } = data.meta;
        const info = document.createElement("span");
        info.style.color = "var(--ec-text-muted)";
        info.textContent = `${total} registros · página ${page}/${pages}`;
        const prev = document.createElement("button");
        prev.className = "ec-btn"; prev.style.width = "auto"; prev.textContent = "‹ Anterior";
        prev.disabled = page <= 1;
        prev.onclick = () => { currentPage = page - 1; loadTable(); };
        const next = document.createElement("button");
        next.className = "ec-btn"; next.style.width = "auto"; next.textContent = "Siguiente ›";
        next.disabled = page >= pages;
        next.onclick = () => { currentPage = page + 1; loadTable(); };
        pager.innerHTML = "";
        pager.appendChild(info); pager.appendChild(prev); pager.appendChild(next);
      } else {
        pager.innerHTML = "";
      }
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  }

  const modal = document.getElementById("modal");
  const form = document.getElementById("form");
  document.getElementById("newBtn").onclick = () => openModal(null);
  document.getElementById("cancelBtn").onclick = () => (modal.style.display = "none");

  function fieldHtml(f) {
    const val = f.default ?? "";
    const req = f.required ? "required" : "";
    if (f.type === "checkbox")
      return `<div class="ec-field"><label>${f.label}</label><input type="checkbox" id="f_${f.name}" ${f.default ? "checked" : ""}></div>`;
    if (f.type === "select")
      return `<div class="ec-field"><label>${f.label}</label><select class="ec-input" id="f_${f.name}">${
        f.options.map((o) => `<option ${o === val ? "selected" : ""}>${o}</option>`).join("")}</select></div>`;
    if (f.type === "fkey")
      return `<div class="ec-field"><label>${f.label}</label><select class="ec-input" id="f_${f.name}" ${f.required ? "required" : ""}><option value="">—</option></select></div>`;
    return `<div class="ec-field"><label>${f.label}${f.hint ? ` <small>(${f.hint})</small>` : ""}</label>
      <input class="ec-input" id="f_${f.name}" type="${f.type}" value="${val}" ${req}></div>`;
  }

  function openModal(id) {
    editingId = id;
    const e = ENTITIES[current];
    document.getElementById("modalTitle").textContent = (id ? "Editar" : "Nuevo") + " · " + e.label;
    form.innerHTML = e.fields.map(fieldHtml).join("");
    populateFk(e);
    document.getElementById("formError").textContent = "";
    modal.style.display = "flex";
  }

  // Llena los selects tipo fkey con opciones del tenant (id -> etiqueta).
  function populateFk(e, values) {
    (e.fields || []).forEach((f) => {
      if (f.type !== "fkey") return;
      const sel = document.getElementById(`f_${f.name}`);
      if (!sel) return;
      window.ecRequest("GET", `/${f.api}`)
        .then((d) => {
          const rows = d.data || [];
          sel.innerHTML =
            `<option value="">—</option>` +
            rows.map((r) => `<option value="${r.id}">${r[f.labelField] ?? r.id}</option>`).join("");
          if (values && values[f.name] != null) sel.value = values[f.name];
        })
        .catch(() => {});
    });
  }

  document.getElementById("saveBtn").onclick = async () => {
    const e = ENTITIES[current];
    const body = {};
    for (const f of e.fields) {
      const el = document.getElementById(`f_${f.name}`);
      if (f.type === "checkbox") body[f.name] = el.checked;
      else if (el.value !== "") body[f.name] = (f.type === "number" || f.type === "fkey") ? Number(el.value) : el.value;
    }
    try {
      if (editingId) await api("PUT", `/${e.api}/${editingId}`, body);
      else await api("POST", `/${e.api}`, body);
      modal.style.display = "none"; loadTable();
      Swal.fire("OK", "Guardado correctamente", "success");
    } catch (err) { document.getElementById("formError").textContent = err.message; }
  };

  window.editItem = async (id) => {
    const e = ENTITIES[current];
    const data = await api("GET", `/${e.api}/${id}`);
    const item = data.data;
    openModal(id);
    populateFk(e, item);
    for (const f of e.fields) {
      if (f.type === "fkey") continue;
      const el = document.getElementById(`f_${f.name}`);
      if (!el) continue;
      if (f.type === "checkbox") el.checked = !!item[f.name];
      else if (f.type === "select") el.value = item[f.name] ?? "";
      else el.value = item[f.name] ?? "";
    }
  };

  window.deleteItem = async (id) => {
    const e = ENTITIES[current];
    const r = await Swal.fire({ title: "¿Eliminar?", icon: "warning", showCancelButton: true, confirmButtonText: "Sí" });
    if (!r.isConfirmed) return;
    try { await api("DELETE", `/${e.api}/${id}`); loadTable(); }
    catch (err) { Swal.fire("Error", err.message, "error"); }
  };

  selectEntity(initial);
}
