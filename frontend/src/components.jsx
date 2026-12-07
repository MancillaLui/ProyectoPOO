import { useEffect, useId, useRef, useState } from "react";
import {
  X,
  Search,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  Inbox,
  LoaderCircle,
} from "lucide-react";
import { iniciales } from "./api";

export function Avatar({ nombre, color = 0, size = "" }) {
  return (
    <span className={`avatar avatar-${color % 6} ${size}`} aria-hidden="true">
      {iniciales(nombre)}
    </span>
  );
}

export function Badge({ children, tone = "neutral" }) {
  return <span className={`badge badge-${tone}`}>{children}</span>;
}

export function Select({ children, className = "", ...props }) {
  return (
    <span className={`select-wrap ${className}`}>
      <select {...props}>{children}</select>
      <ChevronDown size={16} aria-hidden="true" />
    </span>
  );
}

export function SearchBox({ value, onChange, placeholder, label = "Buscar" }) {
  return (
    <label className="search-box">
      <Search size={18} aria-hidden="true" />
      <span className="sr-only">{label}</span>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder}
      />
    </label>
  );
}

export function Empty({ title, text, action, actionText = "Crear registro" }) {
  return (
    <div className="empty-state">
      <span className="empty-icon">
        <Inbox size={27} />
      </span>
      <h3>{title}</h3>
      {text && <p>{text}</p>}
      {action && (
        <button className="button secondary" onClick={action}>
          {actionText}
        </button>
      )}
    </div>
  );
}

export function Pagination({ total, page, setPage, size = 10 }) {
  const pages = Math.max(1, Math.ceil(total / size));
  return (
    <div className="pagination">
      <span>
        {total
          ? `${page * size + 1}–${Math.min((page + 1) * size, total)} de ${total}`
          : "0 resultados"}
      </span>
      <div>
        <button
          aria-label="Página anterior"
          disabled={page === 0}
          onClick={() => setPage(page - 1)}
        >
          <ChevronLeft size={18} />
        </button>
        <span>
          Página {page + 1} de {pages}
        </span>
        <button
          aria-label="Página siguiente"
          disabled={page + 1 >= pages}
          onClick={() => setPage(page + 1)}
        >
          <ChevronRight size={18} />
        </button>
      </div>
    </div>
  );
}

export function Dialog({
  title,
  subtitle,
  children,
  onClose,
  busy = false,
  wide = false,
}) {
  const ref = useRef(null);
  const id = useId();
  useEffect(() => {
    const dialog = ref.current;
    dialog.showModal();
    return () => dialog.close();
  }, []);
  return (
    <dialog
      ref={ref}
      className={`dialog ${wide ? "dialog-wide" : ""}`}
      aria-labelledby={id}
      onCancel={(event) => {
        event.preventDefault();
        if (!busy) onClose();
      }}
    >
      <header className="dialog-header">
        <div>
          <h2 id={id}>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
        <button
          className="icon-button"
          aria-label="Cerrar"
          disabled={busy}
          onClick={onClose}
        >
          <X size={21} />
        </button>
      </header>
      {children}
    </dialog>
  );
}

// Reutilización de componentes React por props; no es herencia entre clases.
export function DataForm({
  modal,
  onSubmit,
  onClose,
  busy,
  error,
  fieldErrors,
}) {
  const [values, setValues] = useState(() =>
    Object.fromEntries(modal.fields.map((f) => [f.name, f.value ?? ""])),
  );
  const [file, setFile] = useState(null);
  const [localError, setLocalError] = useState("");
  const id = useId();
  function submit(event) {
    event.preventDefault();
    setLocalError("");
    if (
      modal.upload &&
      (!file || file.size === 0 || file.size > 25 * 1024 * 1024)
    ) {
      setLocalError("Selecciona un archivo con contenido de hasta 25 MB.");
      return;
    }
    onSubmit(values, file);
  }
  return (
    <Dialog
      title={modal.title}
      subtitle={modal.subtitle}
      onClose={onClose}
      busy={busy}
      wide={modal.wide}
    >
      <form onSubmit={submit} className="data-form">
        <div className="form-content">
          {modal.before}
          <div className="form-grid">
            {modal.fields.map((field) => {
              const fieldId = `${id}-${field.name}`;
              const props = {
                id: fieldId,
                name: field.name,
                required: field.required !== false,
                disabled: busy,
                value: values[field.name],
                onChange: (e) =>
                  setValues({ ...values, [field.name]: e.target.value }),
                "aria-invalid": Boolean(fieldErrors[field.name]),
              };
              return (
                <div
                  className={`form-field ${field.full || field.type === "textarea" || field.type === "choice" ? "full-width" : ""}`}
                  key={field.name}
                >
                  <label htmlFor={fieldId}>
                    {field.label}
                    {field.optional && (
                      <span className="optional">Opcional</span>
                    )}
                  </label>
                  {field.type === "select" ? (
                    <Select {...props}>
                      <option value="" disabled>
                        Seleccionar…
                      </option>
                      {field.options.map((o) => (
                        <option key={o.value} value={o.value}>
                          {o.label}
                        </option>
                      ))}
                    </Select>
                  ) : field.type === "textarea" ? (
                    <textarea
                      {...props}
                      rows={field.rows || 4}
                      placeholder={field.placeholder || ""}
                    />
                  ) : field.type === "choice" ? (
                    <fieldset id={fieldId} className="choice-group">
                      <legend className="sr-only">{field.label}</legend>
                      {field.options.map((o) => (
                        <label
                          className={`choice ${values[field.name] === o.value ? "chosen" : ""}`}
                          key={o.value}
                        >
                          <input
                            type="radio"
                            name={field.name}
                            value={o.value}
                            checked={values[field.name] === o.value}
                            required
                            disabled={busy}
                            onChange={props.onChange}
                          />
                          {o.label}
                        </label>
                      ))}
                    </fieldset>
                  ) : (
                    <input
                      {...props}
                      type={field.type || "text"}
                      placeholder={field.placeholder || ""}
                      min={field.min}
                      max={field.max}
                      step={field.type === "number" ? "any" : undefined}
                      autoComplete={
                        field.type === "password" ? "new-password" : "off"
                      }
                    />
                  )}
                  {field.help && <small>{field.help}</small>}
                  {fieldErrors[field.name] && (
                    <small className="field-error">
                      {fieldErrors[field.name]}
                    </small>
                  )}
                </div>
              );
            })}
          </div>
          {modal.upload && (
            <label className="upload-field">
              <span>Archivo de la tarea</span>
              <input
                type="file"
                required
                disabled={busy}
                onChange={(e) => setFile(e.target.files[0] || null)}
              />
              <small>Hasta 25 MB. El archivo se guardará en tu equipo.</small>
            </label>
          )}
          {(error || localError) && (
            <div className="form-error" role="alert">
              {localError || error}
            </div>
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
            {busy && <LoaderCircle className="spin" size={17} />}
            {busy ? "Guardando…" : modal.submit || "Guardar"}
          </button>
        </footer>
      </form>
    </Dialog>
  );
}
