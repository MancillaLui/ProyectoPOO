// POO en JavaScript: herencia de Error y datos adicionales para errores de la API.
export class ErrorApi extends Error {
  constructor(message, status, campos = []) {
    super(message);
    this.status = status;
    this.campos = campos;
  }
}

export async function solicitar(ruta, { method = "GET", datos, archivo } = {}) {
  let respuesta;
  try {
    respuesta = await fetch(`/api/${ruta}`, {
      method,
      headers: archivo ? undefined : { "Content-Type": "application/json" },
      body: archivo || (datos ? JSON.stringify(datos) : undefined),
    });
  } catch {
    throw new ErrorApi(
      "No se pudo conectar con Python. Comprueba que el servidor esté abierto.",
      0,
    );
  }
  const contenido = await respuesta.json().catch(() => ({}));
  if (!respuesta.ok) {
    throw new ErrorApi(
      contenido.detail || "No se pudo completar la operación.",
      respuesta.status,
      contenido.campos,
    );
  }
  return contenido;
}

export const nombreCompleto = (persona) =>
  persona ? `${persona.nombre} ${persona.apellido}` : "Sin asignar";
export const iniciales = (nombre = "") =>
  nombre
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0])
    .join("");
export const fecha = (valor, opciones = {}) =>
  valor
    ? new Intl.DateTimeFormat("es-PE", {
        day: "2-digit",
        month: "short",
        ...opciones,
      }).format(new Date(`${valor.slice(0, 10)}T12:00:00`))
    : "Sin fecha";
export const numero = (valor) =>
  new Intl.NumberFormat("es-PE", { maximumFractionDigits: 1 }).format(valor);
export const hoy = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
};
