import { useEffect, useState } from "react";
import {
  GraduationCap,
  Download,
  ShieldCheck,
  Database,
  Plus,
  Trash2,
} from "lucide-react";
import { Dialog, Select, Empty } from "./components";
import { solicitar, nombreCompleto, hoy } from "./api";

export function Login({ onLogin }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function entrar(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    const datos = Object.fromEntries(new FormData(event.currentTarget));
    try {
      onLogin(await solicitar("acceso", { method: "POST", datos }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="login-shell">
      <section className="login-story">
        <GraduationCap size={52} />
        <span className="eyebrow">AULA · GESTIÓN ACADÉMICA</span>
        <h1>
          Un espacio para aprender.
          <br />
          Todo conectado.
        </h1>
        <p>
          Cursos, tareas, evaluaciones y seguimiento académico en una sola
          plataforma.
        </p>
        <div className="login-pills">
          <span>Python y POO</span>
          <span>React</span>
          <span>SQLite</span>
        </div>
      </section>
      <section className="login-card">
        <ShieldCheck size={32} />
        <h2>Bienvenido a Aula</h2>
        <p>Ingresa con tu código institucional.</p>
        <form onSubmit={entrar}>
          <label>
            Código institucional
            <input
              name="codigo"
              required
              autoComplete="username"
              placeholder="ADM001"
            />
          </label>
          <label>
            Contraseña
            <input
              name="contrasenia"
              type="password"
              required
              autoComplete="current-password"
            />
          </label>
          {error && (
            <p className="error-banner" role="alert">
              {error}
            </p>
          )}
          <button className="button primary" disabled={busy}>
            {busy ? "Ingresando…" : "Iniciar sesión"}
          </button>
        </form>
        <div className="demo-access">
          <strong>Accesos de demostración</strong>
          <p>
            Administrador: ADM001
            <br />
            Docente: DOC001
            <br />
            Estudiante: EST001
          </p>
          <p>
            Contraseña: <code>AulaDemo2026</code>
          </p>
        </div>
      </section>
    </main>
  );
}

export function ContextSelector({
  course,
  unit,
  session,
  exam,
  selectUnit,
  selectSession,
  selectExam,
  openForm,
  staff,
}) {
  return (
    <section className="context-controls panel">
      <div className="context-fields">
        <label>
          Unidad
          <Select
            value={unit?.codigo || ""}
            onChange={(e) => selectUnit(e.target.value)}
          >
            {course.detalle_unidades.map((u) => (
              <option key={u.codigo} value={u.codigo}>
                {u.titulo}
              </option>
            ))}
          </Select>
        </label>
        <label>
          Sesión
          <Select
            value={session?.codigo || ""}
            onChange={(e) => selectSession(e.target.value)}
          >
            {!unit?.sesiones.length && <option value="">Sin sesiones</option>}
            {unit?.sesiones.map((s) => (
              <option key={s.codigo} value={s.codigo}>
                {s.fecha} · {s.tema}
              </option>
            ))}
          </Select>
        </label>
        <label>
          Evaluación
          <Select
            value={exam?.codigo || ""}
            onChange={(e) => selectExam(e.target.value)}
          >
            {!session?.examenes.length && (
              <option value="">Sin evaluaciones</option>
            )}
            {session?.examenes.map((e) => (
              <option key={e.codigo} value={e.codigo}>
                {e.titulo}
              </option>
            ))}
          </Select>
        </label>
      </div>
      {staff && course.activo && (
        <div className="button-row">
          <button
            className="button secondary"
            onClick={() => openForm("unidad")}
          >
            <Plus size={16} />
            Unidad
          </button>
          <button
            className="button secondary"
            onClick={() => openForm("sesion")}
          >
            Nueva sesión
          </button>
          {session && (
            <button
              className="button secondary"
              onClick={() => openForm("asistencia")}
            >
              Asistencia
            </button>
          )}
        </div>
      )}
    </section>
  );
}

// El formulario envía datos; FabricaPreguntas construye los objetos en Python.
export function ExamBuilder({ onClose, onSave, busy, error }) {
  const [questions, setQuestions] = useState([
    {
      tipo: "verdadero_falso",
      enunciado: "",
      puntaje: 5,
      correcta: "Verdadero",
      opciones: [],
      criterio: "",
    },
  ]);
  function update(i, field, value) {
    setQuestions((old) =>
      old.map((q, j) => (i === j ? { ...q, [field]: value } : q)),
    );
  }
  function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    onSave({
      titulo: form.get("titulo"),
      duracion: Number(form.get("duracion")),
      preguntas: questions,
    });
  }
  return (
    <Dialog title="Crear evaluación personalizada" onClose={onClose} wide>
      <form onSubmit={submit}>
        <div className="advanced-form">
          <div className="context-fields">
            <label>
              Título
              <input name="titulo" required />
            </label>
            <label>
              Duración orientativa (minutos)
              <input
                name="duracion"
                type="number"
                min="1"
                max="600"
                defaultValue="30"
                required
              />
            </label>
          </div>
          <p>
            Cada tipo de pregunta utiliza su propia regla de evaluación. Las
            abiertas requieren revisión docente.
          </p>
          {questions.map((q, i) => (
            <article className="question-editor" key={i}>
              <div className="section-heading">
                <h3>Pregunta {i + 1}</h3>
                <button
                  type="button"
                  className="icon-button"
                  aria-label={`Eliminar pregunta ${i + 1}`}
                  disabled={questions.length === 1}
                  onClick={() =>
                    setQuestions(questions.filter((_, j) => j !== i))
                  }
                >
                  <Trash2 size={18} />
                </button>
              </div>
              <div className="context-fields">
                <label>
                  Tipo
                  <Select
                    value={q.tipo}
                    onChange={(e) => update(i, "tipo", e.target.value)}
                  >
                    <option value="verdadero_falso">Verdadero o falso</option>
                    <option value="corta">Respuesta corta</option>
                    <option value="multiple">Opción múltiple</option>
                    <option value="abierta">Abierta</option>
                  </Select>
                </label>
                <label>
                  Puntaje
                  <input
                    type="number"
                    min="0.1"
                    max="100"
                    step="0.1"
                    required
                    value={q.puntaje}
                    onChange={(e) =>
                      update(i, "puntaje", Number(e.target.value))
                    }
                  />
                </label>
              </div>
              <label>
                Enunciado
                <textarea
                  required
                  value={q.enunciado}
                  onChange={(e) => update(i, "enunciado", e.target.value)}
                />
              </label>
              {q.tipo === "multiple" && (
                <label>
                  Opciones (una por línea)
                  <textarea
                    required
                    value={q.opciones.join("\n")}
                    onChange={(e) =>
                      update(i, "opciones", e.target.value.split("\n"))
                    }
                  />
                </label>
              )}
              {q.tipo === "abierta" ? (
                <label>
                  Criterio de evaluación
                  <textarea
                    required
                    value={q.criterio}
                    onChange={(e) => update(i, "criterio", e.target.value)}
                  />
                </label>
              ) : q.tipo === "verdadero_falso" ? (
                <label>
                  Respuesta correcta
                  <Select
                    value={q.correcta}
                    onChange={(e) => update(i, "correcta", e.target.value)}
                  >
                    <option>Verdadero</option>
                    <option>Falso</option>
                  </Select>
                </label>
              ) : (
                <label>
                  Respuesta correcta
                  <input
                    required
                    value={q.correcta}
                    onChange={(e) => update(i, "correcta", e.target.value)}
                  />
                </label>
              )}
            </article>
          ))}
          <button
            type="button"
            className="button secondary"
            onClick={() =>
              setQuestions([
                ...questions,
                {
                  tipo: "corta",
                  enunciado: "",
                  puntaje: 5,
                  correcta: "",
                  opciones: [],
                  criterio: "",
                },
              ])
            }
          >
            <Plus size={16} />
            Agregar pregunta
          </button>
          <p>
            <strong>
              Total: {questions.reduce((sum, q) => sum + q.puntaje, 0)} puntos
            </strong>
          </p>
          {error && (
            <p className="error-banner" role="alert">
              {error}
            </p>
          )}
        </div>
        <footer className="dialog-footer">
          <button
            type="button"
            className="button secondary"
            onClick={onClose}
            disabled={busy}
          >
            Cancelar
          </button>
          <button className="button primary" disabled={busy}>
            Crear evaluación
          </button>
        </footer>
      </form>
    </Dialog>
  );
}

export function Management({ data, openForm }) {
  const [type, setType] = useState("estudiantes");
  const [query, setQuery] = useState("");
  const rows = data[type].filter((r) =>
    `${r.codigo} ${r.nombre} ${r.apellido || ""}`
      .toLowerCase()
      .includes(query.toLowerCase()),
  );
  return (
    <section className="panel">
      <div className="filter-bar">
        <Select
          aria-label="Tipo de registro"
          value={type}
          onChange={(e) => setType(e.target.value)}
        >
          <option value="estudiantes">Estudiantes</option>
          <option value="docentes">Docentes</option>
          <option value="cursos">Cursos</option>
        </Select>
        <input
          aria-label="Buscar registro"
          placeholder="Buscar código o nombre"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
      </div>
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Código</th>
              <th>Registro</th>
              <th>Estado</th>
              <th>Acciones</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.codigo}>
                <td>{r.codigo}</td>
                <td>{type === "cursos" ? r.nombre : nombreCompleto(r)}</td>
                <td>{r.activo ? "Activo" : "Desactivado"}</td>
                <td>
                  <div className="button-row">
                    <button
                      className="text-button"
                      onClick={() =>
                        openForm(
                          type === "cursos" ? "editar_curso" : "editar_usuario",
                          r,
                        )
                      }
                    >
                      Editar
                    </button>
                    <button
                      className="text-button"
                      onClick={() =>
                        openForm("activacion", {
                          ...r,
                          tipo: type === "cursos" ? "curso" : "usuario",
                        })
                      }
                    >
                      {r.activo ? "Desactivar" : "Reactivar"}
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

export function Reports({ data }) {
  const [course, setCourse] = useState("");
  const [report, setReport] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let alive = true;
    setReport(null);
    solicitar(
      `reportes?${new URLSearchParams(course ? { curso: course } : {})}`,
    )
      .then((r) => {
        if (alive) {
          setReport(r);
          setError("");
        }
      })
      .catch((e) => {
        if (alive) setError(e.message);
      });
    return () => {
      alive = false;
    };
  }, [course, data.revision]);
  const link = (format) =>
    `/api/reportes?${new URLSearchParams({ formato: format, ...(course ? { curso: course } : {}) })}`;
  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <h2>Seguimiento académico</h2>
          <p>
            Última entrega e intento de cada actividad; promedios solo de
            trabajos calificados.
          </p>
        </div>
        <div className="button-row">
          <a className="button secondary" href={link("csv")}>
            <Download size={16} />
            CSV
          </a>
          <a className="button primary" href={link("pdf")}>
            PDF
          </a>
        </div>
      </div>
      <div className="filter-bar">
        <Select
          aria-label="Curso del informe"
          value={course}
          onChange={(e) => setCourse(e.target.value)}
        >
          <option value="">Todos mis cursos</option>
          {data.cursos.map((c) => (
            <option value={c.codigo} key={c.codigo}>
              {c.nombre}
            </option>
          ))}
        </Select>
      </div>
      {error && (
        <p role="alert" className="error-banner">
          {error}
        </p>
      )}
      {report ? (
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                {report.columnas.map((c) => (
                  <th key={c}>{c}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {report.filas.map((row, i) => (
                <tr key={i}>
                  {row.map((c, j) => (
                    <td key={j}>{c === "" ? "—" : c}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
          {!report.filas.length && (
            <Empty
              title="Sin matrículas para este informe"
              text="Selecciona otro curso."
            />
          )}
        </div>
      ) : (
        <p className="advanced-form">Cargando informe…</p>
      )}
    </section>
  );
}

export function Backups({ revision, onRestored }) {
  const [file, setFile] = useState(null);
  const [confirm, setConfirm] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function restore(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    const form = new FormData();
    form.append("archivo", file);
    form.append("revision", revision);
    try {
      const r = await solicitar("respaldos/restaurar", {
        method: "POST",
        archivo: form,
      });
      onRestored(r.mensaje);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="backup-grid">
      <section className="panel advanced-form">
        <Database size={32} />
        <h2>Guardar un respaldo</h2>
        <p>
          Descarga la base de datos y los archivos entregados en un ZIP portable
          con verificación de integridad.
        </p>
        <a className="button primary" href="/api/respaldos">
          <Download size={18} />
          Descargar respaldo
        </a>
      </section>
      <section className="panel advanced-form">
        <h2>Restaurar respaldo</h2>
        <p>
          Reemplaza los datos académicos por los del ZIP. Antes se guarda una
          copia de seguridad en <code>datos/respaldos</code>. Se cerrarán las
          sesiones abiertas.
        </p>
        <form onSubmit={restore}>
          <label>
            Archivo ZIP
            <input
              type="file"
              accept=".zip"
              required
              onChange={(e) => setFile(e.target.files[0])}
            />
          </label>
          <label className="confirm-row">
            <input
              type="checkbox"
              checked={confirm}
              onChange={(e) => setConfirm(e.target.checked)}
              required
            />
            Entiendo que se reemplazarán los datos actuales.
          </label>
          {error && (
            <p className="error-banner" role="alert">
              {error}
            </p>
          )}
          <button
            className="button primary"
            disabled={busy || !file || !confirm}
          >
            {busy ? "Restaurando…" : "Restaurar respaldo"}
          </button>
        </form>
      </section>
    </div>
  );
}
