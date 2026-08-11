/* Entidades de la Fase 3 (Personas / Admisión / Matrículas) usando el motor genérico. */
const ENTITIES = {
  personas: {
    label: "Personas (registro)", api: "people/personas",
    columns: ["nombres", "apellidos", "numero_documento", "tipo", "estado"],
    fields: [
      { name: "tipo", label: "Tipo", type: "select", options: ["estudiante", "docente", "administrativo", "padre", "egresado"], required: true },
      { name: "tipo_documento", label: "Tipo doc.", type: "select", options: ["DNI", "CE", "Pasaporte"], default: "DNI" },
      { name: "numero_documento", label: "N° documento", type: "text", required: true },
      { name: "nombres", label: "Nombres", type: "text", required: true },
      { name: "apellidos", label: "Apellidos", type: "text", required: true },
      { name: "fecha_nacimiento", label: "Fecha nac.", type: "date" },
      { name: "sexo", label: "Sexo", type: "select", options: ["M", "F"] },
      { name: "direccion", label: "Dirección", type: "text" },
      { name: "telefono", label: "Teléfono", type: "text" },
      { name: "email", label: "Email", type: "text" },
      { name: "estado", label: "Estado", type: "select", options: ["activo", "inactivo"], default: "activo" },
    ],
  },
  estudiantes: {
    label: "Estudiantes", api: "people/estudiantes",
    columns: ["codigo_matricula", "persona_id", "carrera_id", "estado_academico"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true, hint: "Crear en Personas" },
      { name: "codigo_matricula", label: "Código matrícula", type: "text", required: true },
      { name: "carrera_id", label: "ID Carrera", type: "number" },
      { name: "fecha_ingreso", label: "Fecha ingreso", type: "date", required: true },
      { name: "estado_academico", label: "Estado académico", type: "select", options: ["activo", "egresado", "retirado", "baja"], default: "activo" },
    ],
  },
  docentes: {
    label: "Docentes", api: "people/docentes",
    columns: ["codigo_docente", "persona_id", "especialidad", "activo"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "codigo_docente", label: "Código docente", type: "text", required: true },
      { name: "grado_academico", label: "Grado académico", type: "text" },
      { name: "especialidad", label: "Especialidad", type: "text" },
      { name: "fecha_ingreso", label: "Fecha ingreso", type: "date", required: true },
      { name: "activo", label: "Activo", type: "checkbox", default: true },
    ],
  },
  administrativos: {
    label: "Administrativos", api: "people/administrativos",
    columns: ["codigo", "persona_id", "cargo"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "codigo", label: "Código", type: "text", required: true },
      { name: "cargo", label: "Cargo", type: "text" },
    ],
  },
  padres: {
    label: "Padres / Apoderados", api: "people/padres",
    columns: ["persona_id", "parentesco", "ocupacion"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "parentesco", label: "Parentesco", type: "text" },
      { name: "ocupacion", label: "Ocupación", type: "text" },
      { name: "telefono_emergencia", label: "Tel. emergencia", type: "text" },
    ],
  },
  egresados: {
    label: "Egresados", api: "people/egresados",
    columns: ["persona_id", "fecha_egreso", "resolucion", "mencion"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "fecha_egreso", label: "Fecha egreso", type: "date", required: true },
      { name: "resolucion", label: "Resolución", type: "text" },
      { name: "mencion", label: "Mención", type: "text" },
    ],
  },
  inscripciones: {
    label: "Inscripciones (admision)", api: "admission/inscripciones",
    columns: ["persona_id", "carrera_id", "fecha", "estado", "puntaje"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "carrera_id", label: "ID Carrera", type: "number", required: true },
      { name: "periodo_id", label: "ID Periodo", type: "number" },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "estado", label: "Estado", type: "select", options: ["pendiente", "evaluado", "admitido", "rechazado"], default: "pendiente" },
      { name: "puntaje", label: "Puntaje", type: "number", default: 0 },
      { name: "observacion", label: "Observación", type: "text" },
    ],
  },
  evaluaciones_adm: {
    label: "Evaluaciones admisión", api: "admission/evaluaciones",
    columns: ["inscripcion_id", "nombre", "nota", "peso"],
    fields: [
      { name: "inscripcion_id", label: "ID Inscripción", type: "number", required: true },
      { name: "nombre", label: "Nombre", type: "text", required: true },
      { name: "nota", label: "Nota", type: "number", default: 0 },
      { name: "peso", label: "Peso", type: "number", default: 1 },
    ],
  },
  resultados_adm: {
    label: "Resultados admisión", api: "admission/resultados",
    columns: ["inscripcion_id", "admitido", "resolucion"],
    fields: [
      { name: "inscripcion_id", label: "ID Inscripción", type: "number", required: true },
      { name: "admitido", label: "Admitido", type: "checkbox", default: false },
      { name: "resolucion", label: "Resolución", type: "text" },
      { name: "observacion", label: "Observación", type: "text" },
    ],
  },
  documentos: {
    label: "Documentos", api: "admission/documentos",
    columns: ["persona_id", "tipo_documento", "verificado"],
    fields: [
      { name: "persona_id", label: "ID Persona", type: "number", required: true },
      { name: "tipo_documento", label: "Tipo documento", type: "text", required: true },
      { name: "archivo_url", label: "URL archivo", type: "text" },
      { name: "verificado", label: "Verificado", type: "checkbox", default: false },
    ],
  },
  matriculas: {
    label: "Matrículas", api: "enrollment/matriculas",
    columns: ["estudiante_id", "carrera_id", "estado", "monto", "codigo_qr"],
    fields: [
      { name: "estudiante_id", label: "ID Estudiante", type: "number", required: true },
      { name: "carrera_id", label: "ID Carrera", type: "number", required: true },
      { name: "periodo_id", label: "ID Periodo", type: "number" },
      { name: "ciclo_id", label: "ID Ciclo", type: "number" },
      { name: "turno_id", label: "ID Turno", type: "number" },
      { name: "modalidad_id", label: "ID Modalidad", type: "number" },
      { name: "tipo_matricula_id", label: "ID Tipo matrícula", type: "number" },
      { name: "fecha", label: "Fecha", type: "date", required: true },
      { name: "monto", label: "Monto", type: "number", default: 0 },
      { name: "estado", label: "Tipo matrícula", type: "select", options: ["nueva", "renovacion", "reserva", "traslado", "retiro", "reingreso"], default: "nueva" },
      { name: "contrato_url", label: "URL contrato", type: "text" },
      { name: "observacion", label: "Observación", type: "text" },
    ],
  },
  carga: {
    label: "Carga académica", api: "enrollment/carga-academica",
    columns: ["matricula_id", "asignatura", "docente_id", "ciclo_id"],
    fields: [
      { name: "matricula_id", label: "ID Matrícula", type: "number", required: true },
      { name: "asignatura", label: "Asignatura", type: "text", required: true },
      { name: "docente_id", label: "ID Docente", type: "number" },
      { name: "ciclo_id", label: "ID Ciclo", type: "number" },
    ],
  },
};

initCrud(ENTITIES, "personas");
