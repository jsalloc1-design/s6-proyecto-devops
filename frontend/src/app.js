// Interfaz del catálogo. Todas las rutas son RELATIVAS (/api/..., /health):
// el navegador habla solo con Nginx (localhost:8080) y Nginx reenvía a "api:5000"
// dentro de la red de Docker Compose. La API nunca se expone al anfitrión.

const estado = { categoria: "", texto: "" };
const $ = (id) => document.getElementById(id);

async function obtener(ruta) {
  const r = await fetch(ruta, { headers: { Accept: "application/json" } });
  if (!r.ok) throw new Error(`${ruta} respondió ${r.status}`);
  return { datos: await r.json(), servidoPor: r.headers.get("X-Servido-Por") };
}

async function verificarEstado() {
  try {
    const { datos, servidoPor } = await obtener("/health");
    $("estado").className = "estado ok";
    $("estado-texto").textContent = "Servicio operativo";
    $("estado-detalle").textContent = `API v${datos.version} · ${datos.entorno} · ${datos.documentos_cargados} documentos`;
    $("unidad").textContent = datos.unidad;
    if (servidoPor) $("origen").textContent = `Respuesta servida por: ${servidoPor}`;
  } catch (e) {
    $("estado").className = "estado error";
    $("estado-texto").textContent = "Servicio no disponible";
    $("estado-detalle").textContent = e.message;
  }
}

async function cargarCategorias() {
  const { datos } = await obtener("/api/categorias");
  const cont = $("categorias");
  const boton = (nombre, etiqueta) => {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = etiqueta;
    b.dataset.categoria = nombre;
    b.className = nombre === estado.categoria ? "activo" : "";
    b.onclick = () => { estado.categoria = nombre; marcarActivo(); cargarDocumentos(); };
    return b;
  };
  cont.replaceChildren(boton("", "Todas"), ...datos.categorias.map((c) => boton(c.nombre, `${c.nombre} (${c.cantidad})`)));
}

function marcarActivo() {
  document.querySelectorAll("#categorias button").forEach((b) => {
    b.className = b.dataset.categoria === estado.categoria ? "activo" : "";
  });
}

async function cargarDocumentos() {
  const params = new URLSearchParams();
  if (estado.categoria) params.set("categoria", estado.categoria);
  if (estado.texto) params.set("q", estado.texto);
  try {
    const { datos } = await obtener(`/api/documentos?${params}`);
    $("resumen").textContent = `${datos.total} documento(s)${estado.categoria ? " en " + estado.categoria : ""}`;
    $("filas").replaceChildren(...datos.documentos.map((d) => {
      const tr = document.createElement("tr");
      [d.codigo, d.titulo, d.categoria, d.version, d.actualizado].forEach((v) => {
        const td = document.createElement("td");
        td.textContent = v;
        tr.appendChild(td);
      });
      const td = document.createElement("td");
      const s = document.createElement("span");
      s.className = d.vigente ? "etiqueta vigente" : "etiqueta obsoleto";
      s.textContent = d.vigente ? "Vigente" : "No vigente";
      td.appendChild(s);
      tr.appendChild(td);
      return tr;
    }));
  } catch (e) {
    $("resumen").textContent = `No se pudo cargar el catálogo: ${e.message}`;
    $("filas").replaceChildren();
  }
}

let espera;
$("busqueda").addEventListener("input", (ev) => {
  clearTimeout(espera);
  espera = setTimeout(() => { estado.texto = ev.target.value.trim(); cargarDocumentos(); }, 250);
});

verificarEstado();
cargarCategorias().catch(() => {});
cargarDocumentos();
setInterval(verificarEstado, 15000);
