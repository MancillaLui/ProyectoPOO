import { nombreCompleto, hoy } from "./api";

const opciones = (personas) =>
  personas.map((p) => ({
    value: p.codigo,
    label: `${nombreCompleto(p)} · ${p.codigo}`,
  }));
const personas = () => [
  {
    name: "codigo",
    label: "Código institucional",
    placeholder: "Código único",
  },
  { name: "nombre", label: "Nombre" },
  { name: "apellido", label: "Apellidos" },
  {
    name: "correo",
    label: "Correo electrónico",
    type: "email",
    placeholder: "nombre@example.com",
  },
  {
    name: "contrasenia",
    label: "Contraseña",
    type: "password",
    help: "Se guardará mediante hash.",
    full: true,
  },
];

// Descriptores de formularios: configuración funcional, no subclases del dominio.
export function crearFormulario(tipo, datos, curso, registro = {}) {
  const base = { method: "POST", fixed: {}, fields: [] };
  const cursos = datos.cursos.map((c) => ({
    value: c.codigo,
    label: `${c.nombre} · ${c.grado}`,
  }));
  switch (tipo) {
    case "editar_usuario":
      return {
        ...base,
        title: "Editar usuario",
        subtitle: registro.codigo,
        method: "PATCH",
        endpoint: `usuarios/${registro.codigo}`,
        fields: [
          { name: "nombre", label: "Nombre", value: registro.nombre },
          { name: "apellido", label: "Apellidos", value: registro.apellido },
          {
            name: "correo",
            label: "Correo",
            type: "email",
            value: registro.correo,
          },
          {
            name: "detalle",
            label:
              registro.especialidad !== undefined ? "Especialidad" : "Sección",
            value: registro.especialidad ?? registro.seccion,
          },
        ],
        submit: "Guardar cambios",
      };
    case "editar_curso":
      return {
        ...base,
        title: "Editar curso",
        subtitle: registro.codigo,
        method: "PATCH",
        endpoint: `cursos/${registro.codigo}`,
        fields: [
          { name: "nombre", label: "Nombre", value: registro.nombre },
          {
            name: "docente",
            label: "Docente asignado",
            type: "select",
            value: registro.docente,
            options: opciones(datos.docentes.filter((d) => d.activo)),
          },
        ],
        submit: "Guardar cambios",
      };
    case "activacion":
      return {
        ...base,
        title: registro.activo ? "Desactivar registro" : "Reactivar registro",
        subtitle: "Se conserva el historial de matrículas, entregas y notas.",
        method: "PATCH",
        endpoint: `activacion/${registro.tipo}/${registro.codigo}`,
        fixed: { activo: !registro.activo },
        fields: [],
        submit: registro.activo ? "Confirmar desactivación" : "Reactivar",
      };
    case "unidad":
      return {
        ...base,
        title: "Nueva unidad temática",
        subtitle: curso.nombre,
        endpoint: "unidades",
        fixed: { curso: curso.codigo },
        fields: [{ name: "titulo", label: "Título de la unidad", full: true }],
        submit: "Crear unidad",
      };
    case "sesion":
      return {
        ...base,
        title: "Nueva sesión de clase",
        subtitle: curso.unidad,
        endpoint: "sesiones",
        fixed: { curso: curso.codigo },
        fields: [
          { name: "tema", label: "Tema", full: true },
          {
            name: "fecha",
            label: "Fecha de clase",
            type: "date",
            value: hoy(),
          },
        ],
        submit: "Crear sesión",
      };
    case "docente":
      return {
        ...base,
        title: "Registrar docente",
        subtitle: "Agrega un profesional al equipo académico.",
        endpoint: "docentes",
        fields: [
          ...personas(),
          { name: "especialidad", label: "Especialidad", full: true },
        ],
        submit: "Registrar docente",
      };
    case "curso":
      return {
        ...base,
        title: "Nuevo curso",
        subtitle: "Configura su docente, unidad y primera sesión.",
        endpoint: "cursos",
        focusCourse: true,
        fields: [
          { name: "codigo", label: "Código del curso" },
          { name: "nombre", label: "Nombre de la asignatura" },
          { name: "grado", label: "Grado", value: "3ro" },
          {
            name: "docente",
            label: "Docente asignado",
            type: "select",
            options: opciones(datos.docentes),
          },
          { name: "unidad", label: "Unidad temática", full: true },
          { name: "tema", label: "Tema de la primera sesión", full: true },
        ],
        submit: "Crear curso",
      };
    case "estudiante":
      return {
        ...base,
        title: "Registrar estudiante",
        subtitle:
          "Su primera matrícula se realizará en el curso que selecciones.",
        endpoint: "estudiantes",
        fields: [
          ...personas(),
          {
            name: "curso",
            label: "Curso de matrícula",
            type: "select",
            options: cursos,
            value: curso?.codigo,
          },
          { name: "seccion", label: "Sección", placeholder: "A", value: "A" },
        ],
        submit: "Registrar estudiante",
      };
    case "matricula": {
      const disponibles = datos.cursos.filter(
        (c) =>
          c.grado === registro.grado && !registro.cursos.includes(c.codigo),
      );
      return {
        ...base,
        title: "Matricular en otro curso",
        subtitle: nombreCompleto(registro),
        endpoint: "matriculas",
        fixed: { estudiante: registro.codigo },
        fields: [
          {
            name: "curso",
            label: "Curso del mismo grado",
            type: "select",
            options: disponibles.map((c) => ({
              value: c.codigo,
              label: c.nombre,
            })),
            full: true,
          },
        ],
        submit: "Matricular",
      };
    }
    case "asistencia":
      return {
        ...base,
        title: "Registrar asistencia",
        subtitle: `${curso.nombre} · Sesión activa`,
        endpoint: "asistencias",
        fixed: { curso: curso.codigo },
        fields: [
          {
            name: "estudiante",
            label: "Estudiante",
            type: "select",
            options: opciones(
              datos.estudiantes.filter((e) =>
                curso.estudiantes.includes(e.codigo),
              ),
            ),
            value: registro.codigo || "",
            full: true,
          },
          {
            name: "estado",
            label: "Estado de asistencia",
            type: "choice",
            value: "PRESENTE",
            options: ["PRESENTE", "TARDANZA", "AUSENTE"].map((v) => ({
              value: v,
              label: v[0] + v.slice(1).toLowerCase(),
            })),
          },
        ],
        submit: "Guardar asistencia",
      };
    case "tarea":
      return {
        ...base,
        title: "Nueva tarea",
        subtitle: curso.nombre,
        endpoint: "tareas",
        fixed: { curso: curso.codigo },
        fields: [
          { name: "titulo", label: "Título de la actividad", full: true },
          { name: "descripcion", label: "Instrucciones", type: "textarea" },
          {
            name: "fecha_limite",
            label: "Fecha límite",
            type: "date",
            value: hoy(),
            full: true,
          },
        ],
        submit: "Crear tarea",
      };
    case "entrega":
      return {
        ...base,
        title: "Entregar tarea",
        subtitle: registro.titulo,
        endpoint: "entregas",
        upload: true,
        fixed: { curso: curso.codigo, tarea: registro.codigo },
        fields: [
          {
            name: "estudiante",
            label: "Estudiante",
            type: "select",
            options: opciones(
              datos.estudiantes.filter((e) =>
                curso.estudiantes.includes(e.codigo),
              ),
            ),
            full: true,
          },
        ],
        submit: "Registrar entrega",
      };
    case "calificacion":
      return {
        ...base,
        title: "Calificar entrega",
        subtitle: nombreCompleto(
          datos.estudiantes.find((e) => e.codigo === registro.estudiante),
        ),
        endpoint: "entregas/calificacion",
        method: "PATCH",
        fixed: {
          curso: curso.codigo,
          tarea: registro.tarea,
          entrega: registro.codigo,
        },
        fields: [
          {
            name: "nota",
            label: "Nota sobre 20",
            type: "number",
            min: 0,
            max: 20,
            value: registro.estado === "CALIFICADA" ? registro.nota : "",
            full: true,
          },
          {
            name: "observaciones",
            label: "Observaciones",
            type: "textarea",
            value: registro.observaciones,
            required: false,
            optional: true,
          },
        ],
        transform: (v) => ({ ...v, nota: Number(v.nota) }),
        submit: "Guardar calificación",
      };
    case "responder":
      return {
        ...base,
        title: "Responder evaluación",
        subtitle: `${curso.examen.titulo} · ${curso.examen.maximo} puntos`,
        wide: true,
        endpoint: "examenes/respuestas",
        fixed: { curso: curso.codigo },
        fields: [
          {
            name: "estudiante",
            label: "Estudiante",
            type: "select",
            options: opciones(
              datos.estudiantes.filter((e) =>
                curso.estudiantes.includes(e.codigo),
              ),
            ),
            full: true,
          },
          ...curso.examen.preguntas.map((p, i) => ({
            name: `respuesta_${i}`,
            label: p.enunciado,
            type: p.opciones.length
              ? "choice"
              : p.tipo === "abierta"
                ? "textarea"
                : "text",
            options: p.opciones.map((o) => ({ value: o, label: o })),
            help: `${p.puntaje} puntos${p.tipo === "abierta" ? " · Revisión manual" : ""}`,
            full: true,
          })),
        ],
        transform: (v) => ({
          estudiante: v.estudiante,
          respuestas: curso.examen.preguntas.map((_, i) => v[`respuesta_${i}`]),
        }),
        submit: "Enviar respuestas",
      };
    case "revision": {
      const abiertas = curso.examen.preguntas.filter(
        (p) => p.tipo === "abierta",
      );
      return {
        ...base,
        title: "Revisar respuestas abiertas",
        subtitle: registro.estudiante,
        endpoint: "examenes/revision",
        method: "PATCH",
        fixed: { curso: curso.codigo, rendicion: registro.codigo },
        before: (
          <div className="answer-review">
            {abiertas.map((p) => (
              <section key={p.codigo}>
                <h3>{p.enunciado}</h3>
                <blockquote>
                  {
                    registro.respuestas.find((r) => r.pregunta === p.codigo)
                      ?.texto
                  }
                </blockquote>
                <p>Criterio: {p.criterio}</p>
              </section>
            ))}
          </div>
        ),
        fields: abiertas.map((p) => ({
          name: p.codigo,
          label: `${p.codigo}: puntaje sobre ${p.puntaje}`,
          type: "number",
          min: 0,
          max: p.puntaje,
          value: registro.respuestas.find((r) => r.pregunta === p.codigo)
            ?.puntaje,
          full: true,
        })),
        transform: (v) => ({
          puntajes: Object.fromEntries(
            abiertas.map((p) => [p.codigo, Number(v[p.codigo])]),
          ),
        }),
        submit: "Guardar revisión",
      };
    }
    default:
      throw new Error("Formulario no disponible.");
  }
}
