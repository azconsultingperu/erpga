/* Entidades de la Fase 4 (Académico / Evaluaciones / Asistencia) usando el motor genérico. */
const ENTITIES = {
  cursos: {
    label: "Cursos", api: "academic/cursos",
    columns: ["codigo", "nombre", "carrera_id", "ciclo_id", "creditos", "tipo"],
    fields: [
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "carrera_id", label: "ID Carrera", type: "number" },
      { name: "ciclo_id", label: "ID Ciclo", type: "number" },
      { name: "creditos", label: "Créditos", type: "number", default: 3 },
      { name: "horas_teoria", label: "Horas teoría", type: "number", default: 0 },
      { name: "horas_practica", label: "Horas práctica", type: "number", default: 0 },
      { name: "tipo", label: "Tipo", type: "select", options: ["obligatorio", "electivo"], default: "obligatorio" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  mallas: {
    label: "Mallas curriculares", api: "academic/mallas",
    columns: ["nombre", "carrera_id", "is_active"],
    fields: [
      { name: "carrera_id", label: "ID Carrera", type: "number" },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  malla_detalle: {
    label: "Detalle de malla", api: "academic/malla-detalle",
    columns: ["malla_id", "curso_id", "ciclo_id", "tipo"],
    fields: [
      { name: "malla_id", label: "ID Malla", type: "number", required: true },
      { name: "curso_id", label: "ID Curso", type: "number" },
      { name: "ciclo_id", label: "ID Ciclo", type: "number" },
      { name: "tipo", label: "Tipo", type: "select", options: ["obligatorio", "electivo"], default: "obligatorio" },
    ],
  },
  competencias: {
    label: "Competencias", api: "academic/competencias",
    columns: ["nombre", "curso_id", "is_active"],
    fields: [
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "descripcion", label: "Descripción", type: "text" },
      { name: "curso_id", label: "ID Curso", type: "number" },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  resultados: {
    label: "Resultados aprendizaje", api: "academic/resultados-aprendizaje",
    columns: ["competencia_id", "descripcion"],
    fields: [
      { name: "competencia_id", label: "ID Competencia", type: "number", required: true },
      { name: "descripcion", label: "Descripción", type: "text", required: true },
    ],
  },
  secciones: {
    label: "Secciones", api: "academic/secciones",
    columns: ["nombre", "curso_id", "docente_id", "turno_id", "capacidad"],
    fields: [
      { name: "curso_id", label: "Curso", type: "fkey", api: "academic/cursos", labelField: "nombre" },
      { name: "nombre", label: "Nombre (A/B)", type: "text", required: true },
      { name: "docente_id", label: "Docente", type: "fkey", api: "people/docentes", labelField: "codigo_docente" },
      { name: "turno_id", label: "Turno", type: "fkey", api: "config/turnos", labelField: "nombre" },
      { name: "capacidad", label: "Capacidad", type: "number", default: 30 },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  horarios: {
    label: "Horarios", api: "academic/horarios",
    columns: ["seccion_id", "dia", "hora_inicio", "hora_fin", "aula_id"],
    fields: [
      { name: "seccion_id", label: "ID Sección", type: "number", required: true },
      { name: "dia", label: "Día (1=Lun..7=Dom)", type: "number", default: 1 },
      { name: "hora_inicio", label: "Hora inicio", type: "time", required: true },
      { name: "hora_fin", label: "Hora fin", type: "time", required: true },
      { name: "aula_id", label: "ID Aula", type: "number" },
    ],
  },
  evaluaciones: {
    label: "Evaluaciones", api: "evaluation/evaluaciones",
    columns: ["nombre", "seccion_id", "tipo", "peso", "fecha"],
    fields: [
      { name: "seccion_id", label: "Sección", type: "fkey", api: "academic/secciones", labelField: "nombre" },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "tipo", label: "Tipo", type: "select", options: ["examen", "tarea", "proyecto", "participacion"], default: "examen" },
      { name: "peso", label: "Peso", type: "number", default: 1 },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "is_active", label: "Activo", type: "checkbox", default: true },
    ],
  },
  notas: {
    label: "Notas", api: "evaluation/notas",
    columns: ["evaluacion_id", "estudiante_id", "nota"],
    toolbar: [{ name: "consolidado", label: "Consolidado", icon: "fa-solid fa-calculator" }],
    fields: [
      { name: "evaluacion_id", label: "ID Evaluación", type: "number", required: true },
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula", required: true },
      { name: "nota", label: "Nota", type: "number", default: 0 },
    ],
  },
  actas: {
    label: "Actas", api: "evaluation/actas",
    columns: ["seccion_id", "periodo_id", "fecha", "estado"],
    fields: [
      { name: "seccion_id", label: "ID Sección", type: "number" },
      { name: "periodo_id", label: "ID Periodo", type: "number" },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["borrador", "cerrada"], default: "borrador" },
    ],
  },
  asist_est: {
    label: "Asistencia estudiantes", api: "attendance/estudiantes",
    columns: ["estudiante_id", "seccion_id", "fecha", "estado"],
    fields: [
      { name: "estudiante_id", label: "Estudiante", type: "fkey", api: "people/estudiantes", labelField: "codigo_matricula", required: true },
      { name: "seccion_id", label: "Sección", type: "fkey", api: "academic/secciones", labelField: "nombre" },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["presente", "tardanza", "falta", "justificado"], default: "presente" },
    ],
  },
  asist_doc: {
    label: "Asistencia docentes", api: "attendance/docentes",
    columns: ["docente_id", "fecha", "hora_entrada", "hora_salida", "estado"],
    fields: [
      { name: "docente_id", label: "Docente", type: "fkey", api: "people/docentes", labelField: "codigo_docente", required: true },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "hora_entrada", label: "Hora entrada", type: "time" },
      { name: "hora_salida", label: "Hora salida", type: "time" },
      { name: "estado", label: "Estado", type: "select", options: ["presente", "tardanza", "falta", "justificado"], default: "presente" },
    ],
  },
  justificaciones: {
    label: "Justificaciones", api: "attendance/justificaciones",
    columns: ["estudiante_id", "motivo", "estado"],
    fields: [
      { name: "asistencia_id", label: "ID Asistencia (opc.)", type: "number" },
      { name: "estudiante_id", label: "ID Estudiante (opc.)", type: "number" },
      { name: "motivo", label: "Motivo", type: "text", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "aprobada", "rechazada"], default: "pendiente" },
      { name: "archivo_url", label: "URL archivo", type: "text" },
    ],
  },
};

// Handler de la barra de herramientas: consolidado ponderado de notas por sección.
window.__toolbar = {
  async consolidado() {
    const { value: sid } = await Swal.fire({
      title: "Consolidado de notas",
      input: "number", inputLabel: "ID de la sección",
      inputPlaceholder: "Ej. 1", showCancelButton: true, confirmButtonText: "Ver",
    });
    if (!sid) return;
    try {
      const data = await window.ecRequest("GET", `/evaluation/consolidado?seccion_id=${sid}`);
      const rows = data.data || [];
      await window.ecEnsureFk("people/estudiantes", "codigo_matricula");
      const panel = document.getElementById("consolidadoPanel");
      document.querySelector("#consolidadoTable thead").innerHTML =
        "<tr><th>Estudiante</th><th>Promedio</th></tr>";
      document.querySelector("#consolidadoTable tbody").innerHTML = rows.map(
        (r) => `<tr><td>${window.ecFkLabel("people/estudiantes", r.estudiante_id)}</td><td><b>${r.promedio}</b></td></tr>`
      ).join("") || `<tr><td colspan="2">Sin notas registradas</td></tr>`;
      panel.style.display = "block";
    } catch (err) { Swal.fire("Error", err.message, "error"); }
  },
};

initCrud(ENTITIES, "cursos");
