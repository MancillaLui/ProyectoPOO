import { useCallback, useEffect, useState } from "react";
import {
  LayoutDashboard,
  BookOpen,
  Users,
  GraduationCap,
  FileText,
  ClipboardCheck,
  Database,
  Plus,
  Menu,
  X,
  RotateCw,
  CheckCircle2,
  AlertCircle,
  LoaderCircle,
} from "lucide-react";
import { Avatar, Badge, DataForm, Select } from "./components";
import { solicitar, nombreCompleto, fecha, hoy } from "./api";
import { crearFormulario } from "./formularios";
import {
  Home,
  Courses,
  Teachers,
  Students,
  StudentProfile,
  Tasks,
  Exams,
} from "./screens";

import {
  Login,
  ContextSelector,
  ExamBuilder,
  Management,
  Reports,
  Backups,
} from "./advanced";

const paginas = {
  inicio: {
    label: "Inicio",
    title: "Resumen académico",
    subtitle: "La información de tu comunidad educativa, actualizada.",
    icon: LayoutDashboard,
  },
  cursos: {
    title: "Cursos",
    subtitle: "Asignaturas, docentes y actividades del año lectivo.",
    icon: BookOpen,
  },
  estudiantes: {
    title: "Estudiantes",
    subtitle: "Directorio académico y gestión de matrículas.",
    icon: Users,
  },
  docentes: {
    title: "Docentes",
    subtitle: "Conoce y administra el equipo académico.",
    icon: GraduationCap,
  },
  tareas: {
    label: "Tareas",
    title: "Tareas y entregas",
    subtitle: "Actividades, trabajos y calificaciones del curso.",
    icon: FileText,
  },
  evaluaciones: {
    title: "Evaluaciones",
    subtitle: "Preguntas, resultados y revisión de respuestas.",
    icon: ClipboardCheck,
  },
  gestion: {
    title: "Gestión de registros",
    subtitle: "Edición y desactivación con historial académico conservado.",
    icon: Users,
  },
  reportes: {
    title: "Reportes académicos",
    subtitle: "Asistencia, calificaciones y actividades pendientes.",
    icon: FileText,
  },
  respaldos: {
    title: "Respaldos",
    subtitle: "Copias portables de datos y archivos.",
    icon: Database,
  },
};
const nombrePagina = () =>
  Object.hasOwn(paginas, location.hash.slice(1))
    ? location.hash.slice(1)
    : "inicio";

// Componente funcional con hooks: presenta y coordina la POO ejecutada en Python.
export default function App() {
  const [needsLogin, setNeedsLogin] = useState(false);
  const [unitId, setUnitId] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [examId, setExamId] = useState("");
  const [builder, setBuilder] = useState(false);
  const [data, setData] = useState(null);
  const [page, setPage] = useState(nombrePagina);
  const [courseId, setCourseId] = useState(
    () => localStorage.getItem("aula.curso") || "",
  );
  const [teacherFilter, setTeacherFilter] = useState("");
  const [menu, setMenu] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [toast, setToast] = useState("");
  const [modal, setModal] = useState(null);
  const [profile, setProfile] = useState(null);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const estado = await solicitar("estado");
      setData((current) =>
        !current || estado.revision >= current.revision ? estado : current,
      );
      setError("");
      setNeedsLogin(false);
    } catch (err) {
      if (err.status === 401) {
        setData(null);
        setNeedsLogin(true);
      } else setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => {
    load();
  }, [load]);
  useEffect(() => {
    const change = () => {
      setPage(nombrePagina());
      setMenu(false);
    };
    window.addEventListener("hashchange", change);
    return () => window.removeEventListener("hashchange", change);
  }, []);
  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(""), 4500);
    return () => clearTimeout(timer);
  }, [toast]);

  function navigate(next) {
    if (next !== "cursos") setTeacherFilter("");
    setPage(next);
    location.hash = next;
    setMenu(false);
    window.scrollTo({ top: 0, behavior: "instant" });
  }
  function selectCourse(codigo) {
    setCourseId(codigo);
    localStorage.setItem("aula.curso", codigo);
  }
  function openCourse(codigo) {
    selectCourse(codigo);
    navigate("tareas");
  }

  const baseCourse =
    data?.cursos.find((c) => c.codigo === courseId) ||
    data?.cursos.find((c) => c.codigo === data.curso_activo) ||
    data?.cursos[0];
  const unit =
    baseCourse?.detalle_unidades.find((u) => u.codigo === unitId) ||
    baseCourse?.detalle_unidades[0];
  const session =
    unit?.sesiones.find((s) => s.codigo === sessionId) || unit?.sesiones[0];
  const exam =
    session?.examenes.find((e) => e.codigo === examId) || session?.examenes[0];
  const course = baseCourse
    ? {
        ...baseCourse,
        unidad: unit?.titulo,
        sesion: session,
        tareas: session?.tareas || [],
        asistencias: session?.asistencias || [],
        examen: exam,
      }
    : null;
  const admin = data?.usuario.rol === "Administrador";
  const staff = data?.usuario.rol !== "Estudiante";
  const context = {
    unidad_id: unit?.codigo,
    sesion_id: session?.codigo,
    examen_id: exam?.codigo,
  };
  async function logout() {
    await solicitar("salir", { method: "POST" });
    setData(null);
    setNeedsLogin(true);
    setModal(null);
    setProfile(null);
  }
  async function saveExam(values) {
    setSaving(true);
    setFormError("");
    try {
      setData(
        await solicitar("examenes", {
          method: "POST",
          datos: {
            ...values,
            ...context,
            curso: course.codigo,
            revision: data.revision,
          },
        }),
      );
      setBuilder(false);
      setToast("Evaluación creada. Selecciónala en el listado.");
    } catch (err) {
      setFormError(err.message);
      if (err.status === 409) await load();
    } finally {
      setSaving(false);
    }
  }
  const teachers = Object.fromEntries(
    (data?.docentes || []).map((d) => [d.codigo, d]),
  );
  const students = Object.fromEntries(
    (data?.estudiantes || []).map((e) => [e.codigo, e]),
  );

  function openForm(tipo, registro = {}) {
    setProfile(null);
    setFormError("");
    setFieldErrors({});
    const descriptor = crearFormulario(tipo, data, course, registro);
    if (
      [
        "asistencia",
        "tarea",
        "calificacion",
        "responder",
        "revision",
        "entrega",
        "unidad",
        "sesion",
      ].includes(tipo)
    ) {
      descriptor.fixed = { ...descriptor.fixed, ...context };
      if (descriptor.upload) delete descriptor.fixed.examen_id;
    }
    setModal({
      ...descriptor,
      key: crypto.randomUUID(),
    });
  }
  async function save(values, file) {
    if (saving) return;
    setSaving(true);
    setFormError("");
    setFieldErrors({});
    try {
      let result;
      const transformed = modal.transform ? modal.transform(values) : values;
      const payload = {
        ...modal.fixed,
        ...transformed,
        revision: data.revision,
      };
      if (modal.upload) {
        const archivo = new FormData();
        Object.entries(payload).forEach(([key, value]) =>
          archivo.append(key, value),
        );
        archivo.append("archivo", file);
        result = await solicitar(modal.endpoint, {
          method: modal.method,
          archivo,
        });
      } else {
        result = await solicitar(modal.endpoint, {
          method: modal.method,
          datos: payload,
        });
      }
      setData((current) =>
        !current || result.revision >= current.revision ? result : current,
      );
      if (modal.focusCourse) selectCourse(result.curso_activo);
      setModal(null);
      setToast("Cambios guardados en la base de datos.");
    } catch (err) {
      setFormError(err.message);
      setFieldErrors(
        Object.fromEntries((err.campos || []).map((c) => [c.campo, c.mensaje])),
      );
      if (err.status === 409) await load();
      if (err.status === 401) {
        setNeedsLogin(true);
        setData(null);
      }
    } finally {
      setSaving(false);
    }
  }

  const acciones = {
    inicio: ["Ver cursos", () => navigate("cursos"), BookOpen],
    cursos: ["Nuevo curso", () => openForm("curso"), Plus],
    estudiantes: ["Nuevo estudiante", () => openForm("estudiante"), Plus],
    docentes: ["Registrar docente", () => openForm("docente"), Plus],
    tareas: ["Nueva tarea", () => openForm("tarea"), Plus],
    evaluaciones: [
      staff ? "Crear evaluación" : "Responder examen",
      () =>
        staff ? (setFormError(""), setBuilder(true)) : openForm("responder"),
      ClipboardCheck,
    ],
  };
  const [actionText, action, ActionIcon] = acciones[page] || [];
  const allowedPage = !["gestion", "respaldos"].includes(page) || admin;
  const showAction =
    action &&
    (page === "inicio" ||
      (admin && ["cursos", "estudiantes", "docentes"].includes(page)) ||
      (page === "tareas" && staff && session && course.activo) ||
      (page === "evaluaciones" &&
        course?.activo &&
        session &&
        (staff || exam)));
  if (needsLogin)
    return (
      <Login
        onLogin={(estado) => {
          setData(estado);
          setNeedsLogin(false);
          setError("");
          navigate("inicio");
        }}
      />
    );
  const shared = {
    data,
    teachers,
    students,
    course,
    openForm,
    openCourse,
    navigate,
    admin,
    staff,
  };
  return (
    <div className="app-shell">
      {menu && (
        <div className="sidebar-overlay" onClick={() => setMenu(false)} />
      )}
      <aside className={`sidebar ${menu ? "is-open" : ""}`}>
        <a
          href="#inicio"
          className="brand"
          onClick={() => navigate("inicio")}
          aria-label="Aula, inicio"
        >
          <span className="brand-mark">
            <GraduationCap size={28} />
          </span>
          <span>
            aula<span className="brand-dot">.</span>
            <small>Gestión académica</small>
          </span>
        </a>
        <nav aria-label="Navegación principal">
          {Object.entries(paginas)
            .filter(([id]) => admin || !["gestion", "respaldos"].includes(id))
            .map(([id, info]) => (
              <a
                key={id}
                href={`#${id}`}
                className={`nav-item ${page === id ? "active" : ""}`}
                aria-current={page === id ? "page" : undefined}
                onClick={() => navigate(id)}
              >
                <info.icon size={20} />
                <span>{info.label || info.title}</span>
                {id === "estudiantes" && data && (
                  <span className="nav-count">{data.estudiantes.length}</span>
                )}
              </a>
            ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="local-info">
            <Database size={18} />
            <div>
              <strong>Base de datos local</strong>
              <small>SQLite · En este equipo</small>
            </div>
          </div>
          <div className="sidebar-user">
            <Avatar nombre={nombreCompleto(data?.usuario)} color={2} />
            <div>
              <strong>{data?.usuario?.nombre || "Administración"}</strong>
              <small>{data?.usuario.rol}</small>
            </div>
          </div>
        </div>
      </aside>
      <div className="main-shell">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="icon-button mobile-menu"
              aria-label="Abrir menú"
              onClick={() => setMenu(true)}
            >
              <Menu size={22} />
            </button>
            <span className="breadcrumb">
              Aula <span>/</span> {data?.usuario.rol}
            </span>
          </div>
          <div className="topbar-right">
            <span className="top-date">
              {fecha(hoy(), { year: "numeric" })}
            </span>
            <button
              className="icon-button"
              aria-label="Actualizar datos"
              disabled={loading || saving}
              onClick={load}
            >
              <RotateCw size={18} className={loading ? "spin" : ""} />
            </button>
            {data && (
              <button className="text-button" onClick={logout}>
                Salir
              </button>
            )}
            <span className="topbar-divider" />
            <Avatar
              nombre={nombreCompleto(data?.usuario)}
              color={2}
              size="avatar-small"
            />
          </div>
        </header>
        <main className="main-content">
          <div className="page-heading">
            <div>
              <h1>{paginas[page].title}</h1>
              <p>{paginas[page].subtitle}</p>
            </div>
            {data && showAction && (
              <button
                className="button primary"
                onClick={action}
                disabled={saving}
              >
                <ActionIcon size={18} />
                {actionText}
              </button>
            )}
          </div>
          {error && (
            <div className="error-banner" role="alert">
              <AlertCircle size={20} />
              <span>{error}</span>
              <button onClick={load}>Reintentar</button>
            </div>
          )}
          {!data ? (
            <div className="loading-screen">
              <LoaderCircle className="spin" size={32} />
              <h2>
                {loading
                  ? "Cargando tu comunidad académica…"
                  : "La aplicación necesita conectar con Python"}
              </h2>
              <p>
                {loading
                  ? "Recuperando los datos guardados en SQLite."
                  : "Inicia el servidor y pulsa Reintentar."}
              </p>
            </div>
          ) : (
            <>
              {["tareas", "evaluaciones"].includes(page) && course && (
                <div className="course-selector">
                  <label htmlFor="active-course">Curso activo</label>
                  <Select
                    id="active-course"
                    value={course.codigo}
                    onChange={(e) => selectCourse(e.target.value)}
                  >
                    {data.cursos.map((c) => (
                      <option value={c.codigo} key={c.codigo}>
                        {c.nombre} · {c.grado}
                      </option>
                    ))}
                  </Select>
                </div>
              )}
              {["tareas", "evaluaciones"].includes(page) && course && (
                <ContextSelector
                  course={course}
                  unit={unit}
                  session={session}
                  exam={exam}
                  selectUnit={(id) => {
                    setUnitId(id);
                    setSessionId("");
                    setExamId("");
                  }}
                  selectSession={(id) => {
                    setSessionId(id);
                    setExamId("");
                  }}
                  selectExam={setExamId}
                  openForm={openForm}
                  staff={staff}
                />
              )}
              {!allowedPage && (
                <p className="error-banner">
                  Esta página requiere un administrador.
                </p>
              )}
              {page === "gestion" && admin && (
                <Management data={data} openForm={openForm} />
              )}
              {page === "reportes" && <Reports data={data} />}
              {page === "respaldos" && admin && (
                <Backups
                  revision={data.revision}
                  onRestored={(message) => {
                    setToast(message);
                    setNeedsLogin(true);
                    setData(null);
                  }}
                />
              )}
              {page === "inicio" && <Home {...shared} />}
              {page === "cursos" && (
                <Courses
                  {...shared}
                  teacherFilter={teacherFilter}
                  setTeacherFilter={setTeacherFilter}
                />
              )}
              {page === "docentes" && (
                <Teachers
                  {...shared}
                  showTeacherCourses={(id) => {
                    setTeacherFilter(id);
                    navigate("cursos");
                  }}
                />
              )}
              {page === "estudiantes" && (
                <Students {...shared} showProfile={setProfile} />
              )}
              {page === "tareas" && course && session && (
                <Tasks
                  key={`${course.codigo}-${unit?.codigo}-${session?.codigo}-${exam?.codigo}`}
                  {...shared}
                  teacher={teachers[course.docente]}
                />
              )}
              {page === "evaluaciones" && course && session && exam && (
                <Exams
                  key={`${course.codigo}-${unit?.codigo}-${session?.codigo}-${exam?.codigo}`}
                  {...shared}
                  teacher={teachers[course.docente]}
                />
              )}
              {["tareas", "evaluaciones"].includes(page) &&
                (!course || !session || (page === "evaluaciones" && !exam)) && (
                  <div className="panel advanced-form">
                    <h2>
                      {!course
                        ? "No tienes cursos asignados"
                        : !session
                          ? "Esta unidad aún no tiene sesiones"
                          : "Esta sesión aún no tiene evaluaciones"}
                    </h2>
                    <p>
                      {staff
                        ? "Utiliza los controles para agregar contenido académico."
                        : "Tu docente publicará las actividades aquí."}
                    </p>
                  </div>
                )}
              <footer className="page-footer">
                <span>
                  <Database size={14} />
                  Datos guardados localmente en SQLite
                </span>
                <span>Python + POO · React</span>
              </footer>
            </>
          )}
        </main>
      </div>
      {builder && (
        <ExamBuilder
          onClose={() => {
            if (!saving) setBuilder(false);
          }}
          onSave={saveExam}
          busy={saving}
          error={formError}
        />
      )}
      {modal && (
        <DataForm
          key={modal.key}
          modal={modal}
          onSubmit={save}
          onClose={() => {
            if (!saving) setModal(null);
          }}
          busy={saving}
          error={formError}
          fieldErrors={fieldErrors}
        />
      )}
      {profile && (
        <StudentProfile
          student={students[profile.codigo] || profile}
          data={data}
          onClose={() => setProfile(null)}
          openForm={openForm}
          openCourse={openCourse}
        />
      )}
      {toast && (
        <div className="toast" role="status">
          <CheckCircle2 size={19} />
          <span>{toast}</span>
          <button aria-label="Cerrar mensaje" onClick={() => setToast("")}>
            <X size={16} />
          </button>
        </div>
      )}
    </div>
  );
}
