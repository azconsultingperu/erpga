/* Entidades de la Fase 5 (Tesorería / Biblioteca / Reportes / Comunicación) usando el motor genérico. */
const ENTITIES = {
  // --- Tesorería ---
  cajas: {
    label: "Cajas", api: "treasury/cajas",
    columns: ["nombre", "responsable", "saldo_actual", "is_active"],
    toolbar: [{ name: "cierre-detallado", label: "Cierre detallado", icon: "fa-solid fa-cash-register" }],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "responsable", label: "Responsable", type: "text" },
      { name: "saldo_inicial", label: "Saldo inicial", type: "number", default: 0 },
      { name: "saldo_actual", label: "Saldo actual", type: "number", default: 0 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  conceptos: {
    label: "Conceptos", api: "treasury/conceptos",
    columns: ["nombre", "tipo", "monto_referencia", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "tipo", label: "Tipo", type: "select", options: ["ingreso", "egreso"], default: "ingreso" },
      { name: "monto_referencia", label: "Monto referencia", type: "number", default: 0 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  pensiones: {
    label: "Pensiones", api: "treasury/pensiones",
    columns: ["estudiante_id", "monto", "fecha_vencimiento", "monto_pagado", "estado"],
    rowActions: [
      { name: "generarMora", label: "Generar mora", icon: "fa-solid fa-coins" },
      { name: "saldo", label: "Ver saldo", icon: "fa-solid fa-wallet" },
    ],
    fields: [
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula", required: true },
      { name: "periodo_id", label: "ID Periodo", type: "number" },
      { name: "concepto_id", label: "Concepto", type: "fkey", api: "treasury/conceptos", labelField: "nombre" },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "fecha_vencimiento", label: "Fecha venc.", type: "date", required: true },
      { name: "monto_pagado", label: "Monto pagado", type: "number", default: 0 },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "pagado", "moroso"], default: "pendiente" },
    ],
  },
  pagos: {
    label: "Pagos", api: "treasury/pagos",
    columns: ["estudiante_id", "monto", "fecha", "metodo_pago", "comprobante"],
    fields: [
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula" },
      { name: "concepto_id", label: "Concepto", type: "fkey", api: "treasury/conceptos", labelField: "nombre" },
      { name: "caja_id", label: "Caja", type: "fkey", api: "treasury/cajas", labelField: "nombre" },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "metodo_pago", label: "Método", type: "select", options: ["efectivo", "tarjeta", "transferencia"], default: "efectivo" },
      { name: "comprobante", label: "Comprobante", type: "text" },
      { name: "referencia", label: "Referencia", type: "text" },
    ],
  },
  descuentos: {
    label: "Descuentos", api: "treasury/descuentos",
    columns: ["nombre", "porcentaje", "monto_fijo", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "porcentaje", label: "Porcentaje", type: "number", default: 0 },
      { name: "monto_fijo", label: "Monto fijo", type: "number", default: 0 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  becas: {
    label: "Becas", api: "treasury/becas",
    columns: ["estudiante_id", "descripcion", "porcentaje", "estado"],
    fields: [
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula", required: true },
      { name: "descripcion", label: "Descripción", type: "text" },
      { name: "porcentaje", label: "Porcentaje", type: "number", default: 0 },
      { name: "estado", label: "Estado", type: "select", options: ["activa", "inactiva"], default: "activa" },
      { name: "fecha_inicio", label: "Fecha inicio", type: "date" },
      { name: "fecha_fin", label: "Fecha fin", type: "date" },
    ],
  },
  moras: {
    label: "Moras", api: "treasury/moras",
    columns: ["pension_id", "monto", "fecha", "pagado"],
    fields: [
      { name: "pension_id", label: "Pensión", type: "fkey", api: "treasury/pensiones", labelField: "monto", required: true },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "pagado", label: "Pagado", type: "checkbox", default: false },
    ],
  },
  comprobantes: {
    label: "Comprobantes", api: "treasury/comprobantes",
    columns: ["tipo", "serie", "numero", "cliente", "monto", "estado"],
    fields: [
      { name: "tipo", label: "Tipo", type: "select", options: ["factura", "boleta", "nota"], default: "boleta" },
      { name: "serie", label: "Serie", type: "text", required: true },
      { name: "numero", label: "Número", type: "number", required: true },
      { name: "cliente", label: "Cliente", type: "text" },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["emitido", "anulado"], default: "emitido" },
    ],
  },
  // --- Biblioteca ---
  libros: {
    label: "Libros", api: "library/libros",
    columns: ["titulo", "autor", "isbn", "ejemplares", "disponibles"],
    fields: [
      { name: "titulo", label: "Título", type: "text", required: true },
      { name: "autor", label: "Autor", type: "text" },
      { name: "isbn", label: "ISBN", type: "text" },
      { name: "editorial", label: "Editorial", type: "text" },
      { name: "ano", label: "Año", type: "number" },
      { name: "ejemplares", label: "Ejemplares", type: "number", default: 1 },
      { name: "disponibles", label: "Disponibles", type: "number", default: 1 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  inventario: {
    label: "Inventario", api: "library/inventario",
    columns: ["libro_id", "codigo_inventario", "ubicacion", "estado"],
    fields: [
      { name: "libro_id", label: "ID Libro", type: "number", required: true },
      { name: "codigo_inventario", label: "Código inventario", type: "text", required: true },
      { name: "ubicacion", label: "Ubicación", type: "text" },
      { name: "estado", label: "Estado", type: "select", options: ["disponible", "prestado", "dañado"], default: "disponible" },
    ],
  },
  prestamos: {
    label: "Préstamos", api: "library/prestamos",
    columns: ["libro_id", "estudiante_id", "fecha_prestamo", "estado"],
    rowActions: [{ name: "devolver", label: "Devolver", icon: "fa-solid fa-rotate-left" }],
    toolbar: [{ name: "prestar", label: "Prestar libro", icon: "fa-solid fa-hand-holding-hand" }],
    fields: [
      { name: "libro_id", label: "Libro", type: "fkey", api: "library/libros", labelField: "titulo", required: true },
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula" },
      { name: "fecha_prestamo", label: "Fecha préstamo", type: "date", required: true },
      { name: "fecha_devolucion", label: "Fecha devolución", type: "date" },
      { name: "estado", label: "Estado", type: "select", options: ["prestado", "devuelto", "vencido"], default: "prestado" },
    ],
  },
  multas: {
    label: "Multas", api: "library/multas",
    columns: ["prestamo_id", "monto", "pagado", "fecha"],
    fields: [
      { name: "prestamo_id", label: "ID Préstamo", type: "number", required: true },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "pagado", label: "Pagado", type: "checkbox", default: false },
      { name: "fecha", label: "Fecha", type: "date", required: true },
    ],
  },
  // --- Reportes ---
  reportes: {
    label: "Reportes", api: "reports/reportes",
    columns: ["nombre", "modulo", "is_public"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "modulo", label: "Módulo", type: "text", required: true },
      { name: "parametros_json", label: "Parámetros (JSON)", type: "text" },
      { name: "creado_por", label: "ID Usuario", type: "number" },
      { name: "is_public", label: "Público", type: "checkbox", default: false },
    ],
  },
  indicadores: {
    label: "Indicadores/KPIs", api: "reports/indicadores",
    columns: ["nombre", "modulo", "unidad", "meta"],
    toolbar: [{ name: "indicadores", label: "Ver indicadores", icon: "fa-solid fa-chart-line" }],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "modulo", label: "Módulo", type: "text", required: true },
      { name: "formula", label: "Fórmula", type: "text" },
      { name: "unidad", label: "Unidad", type: "text" },
      { name: "meta", label: "Meta", type: "number", default: 0 },
    ],
  },
  // --- Comunicación ---
  plantillas: {
    label: "Plantillas", api: "communication/plantillas",
    columns: ["nombre", "tipo", "asunto"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "tipo", label: "Tipo", type: "select", options: ["correo", "sms", "whatsapp", "push"], default: "correo" },
      { name: "asunto", label: "Asunto", type: "text" },
      { name: "cuerpo", label: "Cuerpo", type: "text" },
    ],
  },
  correos: {
    label: "Correos", api: "communication/correos",
    columns: ["destinatario", "asunto", "estado"],
    rowActions: [{ name: "enviarCorreo", label: "Enviar", icon: "fa-solid fa-paper-plane" }],
    fields: [
      { name: "destinatario", label: "Destinatario", type: "text", required: true },
      { name: "asunto", label: "Asunto", type: "text", required: true },
      { name: "cuerpo", label: "Cuerpo", type: "text" },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "enviado", "error"], default: "pendiente" },
      { name: "usuario_id", label: "ID Usuario", type: "number" },
    ],
  },
  sms: {
    label: "SMS", api: "communication/sms",
    columns: ["telefono", "estado"],
    rowActions: [{ name: "enviarSms", label: "Enviar", icon: "fa-solid fa-paper-plane" }],
    fields: [
      { name: "telefono", label: "Teléfono", type: "text", required: true },
      { name: "mensaje", label: "Mensaje", type: "text", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "enviado", "error"], default: "pendiente" },
    ],
  },
  push: {
    label: "Notificaciones Push", api: "communication/push",
    columns: ["usuario_id", "titulo", "leida"],
    rowActions: [{ name: "enviarPush", label: "Enviar", icon: "fa-solid fa-paper-plane" }],
    fields: [
      { name: "usuario_id", label: "ID Usuario", type: "number" },
      { name: "titulo", label: "Título", type: "text", required: true },
      { name: "mensaje", label: "Mensaje", type: "text" },
      { name: "leida", label: "Leída", type: "checkbox", default: false },
    ],
  },
  whatsapp: {
    label: "WhatsApp", api: "communication/whatsapp",
    columns: ["telefono", "estado"],
    rowActions: [{ name: "enviarWhatsapp", label: "Enviar", icon: "fa-solid fa-paper-plane" }],
    fields: [
      { name: "telefono", label: "Teléfono", type: "text", required: true },
      { name: "mensaje", label: "Mensaje", type: "text", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "enviado", "error"], default: "pendiente" },
    ],
  },
};

// Handlers de acciones de dominio (cálculos) para las filas y la barra de herramientas.
window.__rowActions = {
  async generarMora(id) {
    const r = await Swal.fire({ title: "¿Generar mora?", text: "Se creará si la pensión está vencida.", icon: "question", showCancelButton: true, confirmButtonText: "Generar" });
    if (!r.isConfirmed) return;
    try {
      const data = await window.ecRequest("POST", `/treasury/pensiones/${id}/generar-mora`);
      Swal.fire("OK", data.data ? `Mora: S/ ${data.data.monto}` : "Sin mora nueva", "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async devolver(id) {
    const r = await Swal.fire({ title: "¿Devolver préstamo?", icon: "question", showCancelButton: true, confirmButtonText: "Devolver" });
    if (!r.isConfirmed) return;
    try {
      const data = await window.ecRequest("POST", `/library/prestamos/${id}/devolver`);
      const multa = data.data && data.data.multa ? ` · Multa: S/ ${data.data.multa}` : "";
      Swal.fire("OK", "Devuelto" + multa, "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async saldo(id) {
    try {
      const data = await window.ecRequest("GET", `/treasury/pensiones/${id}/saldo`);
      const d = data.data;
      Swal.fire({
        title: "Resumen de pensión",
        html:
          `<div style="text-align:left">` +
          `<div>Monto: S/ ${d.monto}</div>` +
          `<div>Pagado: S/ ${d.monto_pagado}</div>` +
          `<div>Descuentos: S/ ${d.descuentos}</div>` +
          `<div>Becas: S/ ${d.becas}</div>` +
          `<div>Moras: S/ ${d.moras}</div>` +
          `<div style="font-weight:700;margin-top:6px">Saldo: S/ ${d.saldo}</div>` +
          `</div>`,
        icon: "info",
      });
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
};

window.__toolbar = {
  async prestar() {
    const { value: form } = await Swal.fire({
      title: "Prestar libro",
      html:
        '<input id="sw_libro" class="ec-input" placeholder="ID Libro" type="number">' +
        '<input id="sw_est" class="ec-input" placeholder="ID Estudiante (opc.)" type="number" style="margin-top:8px;">',
      focusConfirm: false,
      showCancelButton: true, confirmButtonText: "Prestar",
      preConfirm: () => ({
        libro_id: Number(document.getElementById("sw_libro").value),
        estudiante_id: document.getElementById("sw_est").value ? Number(document.getElementById("sw_est").value) : null,
      }),
    });
    if (!form || !form.libro_id) return;
    try {
      await window.ecRequest("POST", "/library/prestar", form);
      Swal.fire("OK", "Préstamo registrado", "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async "cierre-detallado"() {
    const hoy = new Date().toISOString().slice(0, 10);
    const { value: form } = await Swal.fire({
      title: "Cierre detallado de caja",
      html:
        '<input id="sw_caja" class="ec-input" type="number" placeholder="ID Caja">' +
        '<input id="sw_fecha" class="ec-input" type="date" value="' + hoy + '" style="margin-top:8px;">',
      focusConfirm: false,
      showCancelButton: true, confirmButtonText: "Ver",
      preConfirm: () => ({
        caja_id: Number(document.getElementById("sw_caja").value),
        fecha: document.getElementById("sw_fecha").value,
      }),
    });
    if (!form || !form.caja_id || !form.fecha) return;
    try {
      const data = await window.ecRequest("GET", `/treasury/cajas/${form.caja_id}/cierre-detallado?fecha=${form.fecha}`);
      const d = data.data;
      const metodos = Object.entries(d.por_metodo)
        .map(([k, v]) => `<div>${k}: S/ ${v}</div>`).join("");
      Swal.fire({
        title: `Cierre ${form.fecha}`,
        html: `<div style="text-align:left"><div>Total: S/ ${d.total}</div>` +
          `<div>Movimientos: ${d.cantidad}</div><div style="margin-top:6px">${metodos}</div></div>`,
        icon: "info",
      });
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async enviarCorreo(id) {
    try {
      const data = await window.ecRequest("POST", `/communication/correos/${id}/enviar`);
      Swal.fire("OK", `Correo: ${data.data.estado}`, "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async enviarSms(id) {
    try {
      const data = await window.ecRequest("POST", `/communication/sms/${id}/enviar`);
      Swal.fire("OK", `SMS: ${data.data.estado}`, "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async enviarWhatsapp(id) {
    try {
      const data = await window.ecRequest("POST", `/communication/whatsapp/${id}/enviar`);
      Swal.fire("OK", `WhatsApp: ${data.data.estado}`, "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async enviarPush(id) {
    try {
      const data = await window.ecRequest("POST", `/communication/push/${id}/enviar`);
      Swal.fire("OK", `Push: ${data.data.estado}`, "success");
      if (window.ecReload) window.ecReload();
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
  async indicadores() {
    try {
      const data = await window.ecRequest("GET", "/reports/kpi");
      const d = data.data;
      Swal.fire({
        title: "Indicadores del colegio",
        html:
          `<div style="text-align:left">` +
          `<div>Pensiones vencidas: <b>${d.pensiones_vencidas}</b></div>` +
          `<div>Libros prestados: <b>${d.libros_prestados}</b></div>` +
          `<div>Promedio general: <b>${d.promedio_general}</b></div>` +
          `<div>Asistencia: <b>${d.porcentaje_asistencia}%</b></div>` +
          `</div>`,
        icon: "info",
      });
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
};

initCrud(ENTITIES, "cajas");
