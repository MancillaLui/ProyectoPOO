import { useEffect, useState } from "react";
import {
  Users,
  GraduationCap,
  BookOpen,
  ClipboardCheck,
  CalendarDays,
  Plus,
  FileText,
  Upload,
  Download,
  Check,
  Eye,
  Mail,
  UserRound,
  SearchX,
} from "lucide-react";
import {
  Avatar,
  Badge,
  Dialog,
  Empty,
  Pagination,
  SearchBox,
  Select,
} from "./components";
import { fecha, hoy, nombreCompleto, numero } from "./api";

export function CourseCard({ curso, docente, index, onOpen }) {
  return (
    <article className={`course-card course-color-${index % 6}`}>
      <div className="course-card-top">
        <span className="course-symbol">
          <BookOpen size={23} />
        </span>
        <Badge>Grado {curso.grado}</Badge>
      </div>
      <h3>{curso.nombre}</h3>
      <p className="course-unit">{curso.unidad}</p>
      <div className="course-teacher">
        <Avatar
          nombre={nombreCompleto(docente)}
          color={index}
          size="avatar-small"
        />
        <span>{nombreCompleto(docente)}</span>
      </div>
      <footer>
        <span>
          <Users size={16} />
          {curso.estudiantes.length} estudiantes
        </span>
        <button className="text-button" onClick={() => onOpen(curso.codigo)}>
          Ver curso
        </button>
      </footer>
    </article>
  );
}

function Metric({ icon: Icon, title, value, detail, color }) {
  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{title}</span>
        <span className={`metric-icon color-${color}`}>
          <Icon size={20} />
        </span>
      </div>
      <strong>{numero(value)}</strong>
      <p>{detail}</p>
    </article>
  );
}

export function Home({ data, teachers, openCourse, navigate }) {
  const entregas = data.cursos.flatMap((c) =>
    c.tareas.flatMap((t) => t.entregas),
  );
  const pendientes = entregas.filter((e) => e.estado !== "CALIFICADA").length;
  const secciones = new Set(data.estudiantes.map((e) => e.seccion)).size;
  const matriculas = data.cursos.reduce((n, c) => n + c.estudiantes.length, 0);
  const tareas = data.cursos
    .flatMap((c) => c.tareas.map((t) => ({ ...t, curso: c })))
    .sort((a, b) => a.fecha_limite.localeCompare(b.fecha_limite))
    .slice(0, 5);
  const asistencias = data.cursos.flatMap((c) => [
    ...new Map(c.asistencias.map((a) => [a.estudiante, a])).values(),
  ]);
  const conteos = ["PRESENTE", "TARDANZA", "AUSENTE"].map(
    (e) => asistencias.filter((a) => a.estado === e).length,
  );
  const porcentaje = asistencias.length
    ? Math.round((conteos[0] * 100) / asistencias.length)
    : 0;
  const segmento = asistencias.length
    ? (conteos[0] * 100) / asistencias.length
    : 0;
  const segundo = asistencias.length
    ? ((conteos[0] + conteos[1]) * 100) / asistencias.length
    : 0;
  return (
    <>
      <section className="welcome-banner">
        <div>
          <Badge tone="light">Año lectivo {new Date().getFullYear()}</Badge>
          <h2>Tu comunidad académica</h2>
          <p>
            {numero(matriculas)} matrículas registradas en {secciones}{" "}
            secciones.
          </p>
        </div>
        <div className="welcome-emblem" aria-hidden="true">
          <GraduationCap size={68} strokeWidth={1.25} />
        </div>
      </section>
      <section className="metric-grid" aria-label="Indicadores académicos">
        <Metric
          icon={Users}
          title="Estudiantes"
          value={data.estudiantes.length}
          detail={`Distribuidos en ${secciones} secciones`}
          color="blue"
        />
        <Metric
          icon={GraduationCap}
          title="Docentes"
          value={data.docentes.length}
          detail="Equipo académico registrado"
          color="teal"
        />
        <Metric
          icon={BookOpen}
          title="Cursos activos"
          value={data.cursos.filter((c) => c.activo).length}
          detail={`${numero(matriculas)} matrículas registradas`}
          color="violet"
        />
        <Metric
          icon={ClipboardCheck}
          title="Por calificar"
          value={pendientes}
          detail="Entregas que requieren revisión"
          color="amber"
        />
      </section>
      <div className="dashboard-columns">
        <div className="dashboard-main">
          <div className="section-heading">
            <div>
              <h2>Tus cursos</h2>
              <p>Explora las asignaturas y sus actividades.</p>
            </div>
            <button className="text-button" onClick={() => navigate("cursos")}>
              Ver todos
            </button>
          </div>
          <div className="course-grid dashboard-courses">
            {data.cursos.slice(0, 4).map((c, i) => (
              <CourseCard
                key={c.codigo}
                curso={c}
                docente={teachers[c.docente]}
                index={i}
                onOpen={openCourse}
              />
            ))}
          </div>
        </div>
        <aside className="dashboard-aside">
          <section className="panel agenda">
            <div className="panel-heading">
              <h2>Agenda de entregas</h2>
              <CalendarDays size={19} />
            </div>
            {tareas.length ? (
              tareas.map((t) => (
                <button
                  className="agenda-item"
                  key={`${t.curso.codigo}-${t.codigo}`}
                  onClick={() => openCourse(t.curso.codigo)}
                >
                  <span className="date-tile">
                    <strong>
                      {new Date(`${t.fecha_limite}T12:00:00`).getDate()}
                    </strong>
                    <span>{fecha(t.fecha_limite, { day: undefined })}</span>
                  </span>
                  <span>
                    <strong>{t.titulo}</strong>
                    <small>{t.curso.nombre}</small>
                  </span>
                  {t.fecha_limite < hoy() && (
                    <Badge tone="amber">Vencida</Badge>
                  )}
                </button>
              ))
            ) : (
              <p className="muted">Todavía no hay tareas registradas.</p>
            )}
          </section>
          <section className="panel attendance-panel">
            <div className="panel-heading">
              <h2>Asistencia registrada</h2>
              <Users size={19} />
            </div>
            <div className="attendance-overview">
              <div
                className="donut"
                style={{
                  background: `conic-gradient(#268777 0% ${segmento}%, #d8a64b ${segmento}% ${segundo}%, #cd7685 ${segundo}% 100%)`,
                }}
              >
                <div>
                  <strong>{porcentaje}%</strong>
                  <span>presentes</span>
                </div>
              </div>
              <div className="attendance-legend">
                {["Presente", "Tardanza", "Ausente"].map((label, i) => (
                  <div key={label}>
                    <span className={`legend-dot dot-${i}`} />
                    <span>{label}</span>
                    <strong>{conteos[i]}</strong>
                  </div>
                ))}
              </div>
            </div>
            <p className="panel-note">
              Último registro por estudiante y curso.
            </p>
          </section>
        </aside>
      </div>
    </>
  );
}

export function Courses({
  data,
  teachers,
  openCourse,
  teacherFilter,
  setTeacherFilter,
  openForm,
}) {
  const [query, setQuery] = useState("");
  const cursos = data.cursos.filter(
    (c) =>
      (!teacherFilter || c.docente === teacherFilter) &&
      `${c.nombre} ${c.codigo} ${nombreCompleto(teachers[c.docente])}`
        .toLocaleLowerCase()
        .includes(query.toLocaleLowerCase()),
  );
  return (
    <>
      <div className="filter-bar">
        <SearchBox
          value={query}
          onChange={setQuery}
          placeholder="Buscar curso, código o docente…"
        />
        <Select
          aria-label="Filtrar por docente"
          value={teacherFilter}
          onChange={(e) => setTeacherFilter(e.target.value)}
        >
          <option value="">Todos los docentes</option>
          {data.docentes.map((d) => (
            <option key={d.codigo} value={d.codigo}>
              {nombreCompleto(d)}
            </option>
          ))}
        </Select>
        <span className="results-count">{cursos.length} cursos</span>
      </div>
      {cursos.length ? (
        <div className="course-grid">
          {cursos.map((c) => (
            <CourseCard
              key={c.codigo}
              curso={c}
              docente={teachers[c.docente]}
              index={data.cursos.indexOf(c)}
              onOpen={openCourse}
            />
          ))}
        </div>
      ) : (
        <Empty
          title="No se encontraron cursos"
          text="Prueba otra búsqueda o agrega una asignatura."
          action={() => openForm("curso")}
          actionText="Crear curso"
        />
      )}
    </>
  );
}

export function Teachers({ data, showTeacherCourses, openForm }) {
  const [query, setQuery] = useState("");
  const docentes = data.docentes.filter((d) =>
    `${nombreCompleto(d)} ${d.codigo} ${d.especialidad}`
      .toLocaleLowerCase()
      .includes(query.toLocaleLowerCase()),
  );
  return (
    <>
      <div className="filter-bar">
        <SearchBox
          value={query}
          onChange={setQuery}
          placeholder="Buscar nombre, código o especialidad…"
        />
        <span className="results-count">{docentes.length} docentes</span>
      </div>
      {docentes.length ? (
        <div className="teacher-grid">
          {docentes.map((d, i) => (
            <article className="teacher-card" key={d.codigo}>
              <div className="teacher-card-top">
                <Avatar
                  nombre={nombreCompleto(d)}
                  color={i}
                  size="avatar-large"
                />
                <Badge>{d.codigo}</Badge>
              </div>
              <h2>{nombreCompleto(d)}</h2>
              <p className="teacher-specialty">{d.especialidad}</p>
              <p className="teacher-email">
                <Mail size={16} />
                {d.correo}
              </p>
              <div className="teacher-course-list">
                {d.cursos.map((id) => (
                  <Badge key={id}>
                    {data.cursos.find((c) => c.codigo === id)?.nombre}
                  </Badge>
                ))}
                {!d.cursos.length && (
                  <span className="muted">Sin cursos asignados</span>
                )}
              </div>
              <footer>
                <span>
                  {d.cursos.length}{" "}
                  {d.cursos.length === 1
                    ? "curso asignado"
                    : "cursos asignados"}
                </span>
                <button
                  className="text-button"
                  onClick={() => showTeacherCourses(d.codigo)}
                >
                  Ver cursos
                </button>
              </footer>
            </article>
          ))}
        </div>
      ) : (
        <Empty
          title="No se encontraron docentes"
          text="Busca otra especialidad o registra un docente."
          action={() => openForm("docente")}
          actionText="Registrar docente"
        />
      )}
    </>
  );
}

export function Students({ data, showProfile, openForm, course, staff }) {
  const [query, setQuery] = useState("");
  const [filterCourse, setFilterCourse] = useState("");
  const [section, setSection] = useState("");
  const [page, setPage] = useState(0);
  const students = data.estudiantes.filter(
    (e) =>
      `${nombreCompleto(e)} ${e.codigo}`
        .toLocaleLowerCase()
        .includes(query.toLocaleLowerCase()) &&
      (!filterCourse || e.cursos.includes(filterCourse)) &&
      (!section || e.seccion === section),
  );
  useEffect(() => setPage(0), [query, filterCourse, section]);
  const actualPage = Math.min(
    page,
    Math.max(0, Math.ceil(students.length / 10) - 1),
  );
  const secciones = [...new Set(data.estudiantes.map((e) => e.seccion))].sort();
  return (
    <>
      <div className="filter-bar">
        <SearchBox
          value={query}
          onChange={setQuery}
          placeholder="Buscar estudiante o código…"
        />
        <Select
          aria-label="Filtrar estudiantes por curso"
          value={filterCourse}
          onChange={(e) => setFilterCourse(e.target.value)}
        >
          <option value="">Todos los cursos</option>
          {data.cursos.map((c) => (
            <option key={c.codigo} value={c.codigo}>
              {c.nombre}
            </option>
          ))}
        </Select>
        <Select
          aria-label="Filtrar por sección"
          value={section}
          onChange={(e) => setSection(e.target.value)}
        >
          <option value="">Todas las secciones</option>
          {secciones.map((s) => (
            <option key={s} value={s}>
              Sección {s}
            </option>
          ))}
        </Select>
      </div>
      <section className="panel table-panel">
        <div className="panel-heading">
          <div>
            <h2>
              Directorio de estudiantes{" "}
              <span className="count-label">{students.length}</span>
            </h2>
            <p>Consulta sus datos y gestiona las matrículas.</p>
          </div>
          {staff && course?.sesion && (
            <button
              className="button secondary"
              disabled={!course?.estudiantes.length || !course?.activo}
              onClick={() => openForm("asistencia")}
            >
              <ClipboardCheck size={17} />
              Registrar asistencia
            </button>
          )}
        </div>
        {students.length ? (
          <>
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Estudiante</th>
                    <th>Código</th>
                    <th>Grado y sección</th>
                    <th>Cursos</th>
                    <th>
                      <span className="sr-only">Acciones</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {students
                    .slice(actualPage * 10, actualPage * 10 + 10)
                    .map((e, i) => (
                      <tr key={e.codigo}>
                        <td>
                          <div className="person-cell">
                            <Avatar nombre={nombreCompleto(e)} color={i} />
                            <div>
                              <strong>{nombreCompleto(e)}</strong>
                              <small>{e.correo}</small>
                            </div>
                          </div>
                        </td>
                        <td className="code-cell">{e.codigo}</td>
                        <td>
                          <Badge>
                            {e.grado} · {e.seccion}
                          </Badge>
                        </td>
                        <td>
                          <span className="inline-icon">
                            <BookOpen size={15} />
                            {e.cursos.length}
                          </span>
                        </td>
                        <td>
                          <button
                            className="text-button"
                            onClick={() => showProfile(e)}
                          >
                            Ver ficha
                          </button>
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
            <Pagination
              total={students.length}
              page={actualPage}
              setPage={setPage}
            />
          </>
        ) : (
          <Empty
            title="No hay estudiantes con estos filtros"
            text="Prueba con otro nombre, curso o sección."
          />
        )}
      </section>
    </>
  );
}

export function StudentProfile({
  student,
  data,
  onClose,
  openForm,
  openCourse,
}) {
  const cursos = data.cursos.filter((c) => student.cursos.includes(c.codigo));
  const disponibles = data.cursos.some(
    (c) => c.grado === student.grado && !student.cursos.includes(c.codigo),
  );
  return (
    <Dialog title="Ficha del estudiante" onClose={onClose} wide>
      <div className="profile-content">
        <div className="profile-heading">
          <Avatar nombre={nombreCompleto(student)} size="avatar-large" />
          <div>
            <h3>{nombreCompleto(student)}</h3>
            <p>{student.codigo}</p>
          </div>
        </div>
        <div className="profile-facts">
          <div>
            <span>Correo electrónico</span>
            <strong>{student.correo}</strong>
          </div>
          <div>
            <span>Grado y sección</span>
            <strong>
              {student.grado} · Sección {student.seccion}
            </strong>
          </div>
        </div>
        <h3 className="profile-section">
          Cursos matriculados{" "}
          <span className="count-label">{cursos.length}</span>
        </h3>
        {cursos.map((c) => (
          <button
            className="profile-course"
            key={c.codigo}
            onClick={() => {
              onClose();
              openCourse(c.codigo);
            }}
          >
            <span className="course-mini-icon">
              <BookOpen size={19} />
            </span>
            <span>
              <strong>{c.nombre}</strong>
              <small>
                {nombreCompleto(
                  data.docentes.find((d) => d.codigo === c.docente),
                )}
              </small>
            </span>
            <Badge>{c.grado}</Badge>
          </button>
        ))}
      </div>
      <footer className="dialog-footer">
        <button className="button secondary" onClick={onClose}>
          Cerrar
        </button>
        {data.usuario.rol === "Administrador" && (
          <button
            className="button primary"
            disabled={!disponibles}
            onClick={() => openForm("matricula", student)}
          >
            <Plus size={17} />
            Matricular en otro curso
          </button>
        )}
      </footer>
    </Dialog>
  );
}

export function CourseContext({ course, teacher }) {
  return (
    <div className="course-context">
      <span className="context-icon">
        <BookOpen size={22} />
      </span>
      <div>
        <strong>{course.nombre}</strong>
        <span>
          {course.unidad} · {course.sesion?.tema}
        </span>
      </div>
      <div className="context-teacher">
        <Avatar nombre={nombreCompleto(teacher)} size="avatar-small" />
        <span>{nombreCompleto(teacher)}</span>
      </div>
    </div>
  );
}

export function Tasks({ course, teacher, students, openForm, staff, data }) {
  const [chosen, setChosen] = useState(course.tareas[0]?.codigo || "");
  const tarea =
    course.tareas.find((t) => t.codigo === chosen) || course.tareas[0];
  return (
    <>
      <CourseContext course={course} teacher={teacher} />
      {course.tareas.length ? (
        <div className="tasks-layout">
          <aside className="task-list">
            <h2>
              Actividades{" "}
              <span className="count-label">{course.tareas.length}</span>
            </h2>
            {course.tareas.map((t) => (
              <button
                className={`task-item ${tarea.codigo === t.codigo ? "selected" : ""}`}
                key={t.codigo}
                onClick={() => setChosen(t.codigo)}
              >
                <span className="task-icon">
                  <FileText size={20} />
                </span>
                <strong>{t.titulo}</strong>
                <span className="task-date">
                  <CalendarDays size={14} />
                  {fecha(t.fecha_limite)}
                </span>
                <span>{t.entregas.length} entregas</span>
              </button>
            ))}
          </aside>
          <section className="panel task-detail">
            <div className="panel-heading">
              <div>
                <h2>{tarea.titulo}</h2>
                <p>
                  Fecha límite ·{" "}
                  {fecha(tarea.fecha_limite, { year: "numeric" })}
                </p>
              </div>
              {data.usuario.rol !== "Docente" && (
                <button
                  className="button primary"
                  disabled={!course?.estudiantes.length || !course?.activo}
                  onClick={() => openForm("entrega", tarea)}
                >
                  <Upload size={17} />
                  Entregar archivo
                </button>
              )}
            </div>
            <p className="task-description">{tarea.descripcion}</p>
            <div className="table-subheading">
              <h3>Entregas y calificaciones</h3>
              <Badge>{tarea.entregas.length} entregas</Badge>
            </div>
            {tarea.entregas.length ? (
              <div className="table-scroll">
                <table>
                  <thead>
                    <tr>
                      <th>Estudiante</th>
                      <th>Archivo</th>
                      <th>Nota</th>
                      <th>
                        <span className="sr-only">Acción</span>
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {tarea.entregas.map((e) => (
                      <tr key={e.codigo}>
                        <td>
                          <strong>
                            {nombreCompleto(students[e.estudiante])}
                          </strong>
                          <small>{e.estudiante}</small>
                        </td>
                        <td>
                          {e.descarga ? (
                            <a className="download-link" href={e.descarga}>
                              <Download size={14} />
                              {e.archivo}
                            </a>
                          ) : (
                            <>
                              <span className="file-name">{e.archivo}</span>
                              <small>Referencia de archivo</small>
                            </>
                          )}
                        </td>
                        <td>
                          <Badge
                            tone={e.estado === "CALIFICADA" ? "green" : "amber"}
                          >
                            {e.estado === "CALIFICADA"
                              ? `${numero(e.nota)} / 20`
                              : "Pendiente"}
                          </Badge>
                          {e.estado === "TARDIA" && (
                            <small>Entrega tardía</small>
                          )}
                        </td>
                        <td>
                          {staff && (
                            <button
                              className="text-button"
                              onClick={() =>
                                openForm("calificacion", {
                                  ...e,
                                  tarea: tarea.codigo,
                                })
                              }
                            >
                              {e.estado === "CALIFICADA"
                                ? "Editar nota"
                                : "Calificar"}
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <Empty
                title="Todavía no hay entregas"
                text="Selecciona un estudiante y adjunta su trabajo."
                action={
                  course.activo &&
                  data.usuario.rol !== "Docente" &&
                  course.estudiantes.length
                    ? () => openForm("entrega", tarea)
                    : undefined
                }
                actionText="Entregar archivo"
              />
            )}
          </section>
        </div>
      ) : (
        <Empty
          title="Crea la primera tarea de este curso"
          text="Agrega instrucciones y una fecha límite para tus estudiantes."
          action={staff ? () => openForm("tarea") : undefined}
          actionText="Nueva tarea"
        />
      )}
    </>
  );
}

// La pantalla muestra resultados; el polimorfismo de evaluación reside en Python.
export function Exams({ course, teacher, students, openForm, staff, admin }) {
  const [tab, setTab] = useState("resultados");
  const examen = course.examen;
  const manual = examen.preguntas.some((p) => p.tipo === "abierta");
  const pendientes = manual
    ? examen.rendiciones.filter((r) => !r.revisada).length
    : 0;
  return (
    <>
      <CourseContext course={course} teacher={teacher} />
      <section className="exam-banner">
        <div className="exam-symbol">
          <ClipboardCheck size={29} />
        </div>
        <div>
          <Badge tone="blue">Evaluación de la sesión</Badge>
          <h2>{examen.titulo}</h2>
          <p>
            {examen.preguntas.length} preguntas · {examen.maximo} puntos ·
            Duración orientativa de {examen.duracion} minutos
          </p>
        </div>
        <div className="exam-stat">
          <strong>{examen.rendiciones.length}</strong>
          <span>exámenes respondidos</span>
        </div>
      </section>
      <div className="tab-bar">
        <div role="tablist" aria-label="Contenido del examen">
          <button
            role="tab"
            aria-selected={tab === "resultados"}
            className={tab === "resultados" ? "active" : ""}
            onClick={() => setTab("resultados")}
          >
            Resultados <span>{examen.rendiciones.length}</span>
          </button>
          <button
            role="tab"
            aria-selected={tab === "preguntas"}
            className={tab === "preguntas" ? "active" : ""}
            onClick={() => setTab("preguntas")}
          >
            Preguntas <span>{examen.preguntas.length}</span>
          </button>
        </div>
        {pendientes > 0 && (
          <Badge tone="amber">{pendientes} pendientes de revisión</Badge>
        )}
      </div>
      {tab === "resultados" ? (
        <section className="panel table-panel">
          {examen.rendiciones.length ? (
            <div className="table-scroll">
              <table>
                <thead>
                  <tr>
                    <th>Estudiante</th>
                    <th>Fecha</th>
                    <th>Puntaje</th>
                    <th>Revisión</th>
                    <th>
                      <span className="sr-only">Acción</span>
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {examen.rendiciones.map((r, i) => (
                    <tr key={r.codigo}>
                      <td>
                        <div className="person-cell">
                          <Avatar
                            nombre={nombreCompleto(students[r.estudiante])}
                            color={i}
                          />
                          <div>
                            <strong>
                              {nombreCompleto(students[r.estudiante])}
                            </strong>
                            <small>{r.estudiante}</small>
                          </div>
                        </div>
                      </td>
                      <td>{fecha(r.fecha)}</td>
                      <td>
                        <div className="score-cell">
                          <strong>
                            {numero(r.nota)} <span>/ {examen.maximo}</span>
                          </strong>
                          <div className="score-bar">
                            <span
                              style={{
                                width: `${Math.max(0, Math.min(100, (r.nota * 100) / examen.maximo))}%`,
                              }}
                            />
                          </div>
                        </div>
                      </td>
                      <td>
                        <Badge tone={r.revisada || !manual ? "green" : "amber"}>
                          {r.revisada || !manual ? "Revisado" : "Pendiente"}
                        </Badge>
                      </td>
                      <td>
                        {staff && manual && (
                          <button
                            className="text-button"
                            onClick={() => openForm("revision", r)}
                          >
                            {r.revisada ? "Ver revisión" : "Revisar"}
                          </button>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <Empty
              title="Todavía no hay exámenes respondidos"
              text="Registra las respuestas de un estudiante matriculado."
              action={
                course.activo && (!staff || admin) && course.estudiantes.length
                  ? () => openForm("responder")
                  : undefined
              }
              actionText="Responder examen"
            />
          )}
        </section>
      ) : (
        <div className="question-list">
          {examen.preguntas.map((p) => (
            <article className="panel question-card" key={p.codigo}>
              <div>
                <Badge>
                  {
                    {
                      verdadero_falso: "Verdadero o falso",
                      multiple: "Opción múltiple",
                      corta: "Respuesta corta",
                      abierta: "Pregunta abierta",
                    }[p.tipo]
                  }
                </Badge>
                <span>{p.puntaje} puntos</span>
              </div>
              <h3>{p.enunciado}</h3>
              {p.opciones.length > 0 && (
                <div className="question-options">
                  {p.opciones.map((o) => (
                    <span key={o}>{o}</span>
                  ))}
                </div>
              )}
              {p.criterio && <p>{p.criterio}</p>}
            </article>
          ))}
        </div>
      )}
    </>
  );
}
