// UPSonify: front
// Habla con la API del back (/api/...) y dibuja la pagina.

const $ = (id) => document.getElementById(id);
let catalogo = [];
let idiomaFiltro = '';

// ================================================================ utilidades

function escapar(texto) {
  const div = document.createElement('div');
  div.textContent = texto == null ? '' : String(texto);
  return div.innerHTML;
}

async function api(ruta, opciones) {
  const respuesta = await fetch(ruta, opciones);
  let datos = null;
  try { datos = await respuesta.json(); } catch (e) { /* sin cuerpo */ }
  if (!respuesta.ok) {
    const mensaje = datos && datos.detail ? datos.detail : 'Error ' + respuesta.status;
    throw new Error(typeof mensaje === 'string' ? mensaje : 'Datos no válidos');
  }
  return datos;
}

let temporizadorAviso = null;
function avisar(mensaje, esError) {
  const aviso = $('aviso');
  aviso.innerHTML = '<svg><use href="#' + (esError ? 'i-cerrar' : 'i-check') + '"/></svg>' + escapar(mensaje);
  aviso.className = 'aviso' + (esError ? ' error' : '');
  aviso.hidden = false;
  clearTimeout(temporizadorAviso);
  temporizadorAviso = setTimeout(() => { aviso.hidden = true; }, 3500);
}

// Cada cancion tiene una caratula de colores que sale de su titulo y artista,
// asi siempre se ve igual y no hace falta descargar imagenes.
const PALETA = [
  ['#7b5cff', '#e64bd0'], ['#ff8a3d', '#e64bd0'], ['#00c6ff', '#0072ff'], ['#f7971e', '#e8590c'],
  ['#11998e', '#38ef7d'], ['#fc466b', '#3f5efb'], ['#8e2de2', '#4a00e0'], ['#f953c6', '#b91d73'],
  ['#43cea2', '#185a9d'], ['#ff5f6d', '#ffc371'], ['#4facfe', '#6a4cf5'], ['#c471f5', '#fa71cd'],
  ['#1f4037', '#99f2c8'], ['#ee0979', '#ff6a00'], ['#3a1c71', '#d76d77'], ['#2b5876', '#4e4376'],
];

function numeroDe(texto) {
  // hash FNV-1a: convierte el texto en un numero que siempre es el mismo
  let h = 2166136261;
  for (let i = 0; i < texto.length; i++) {
    h ^= texto.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  h ^= h >>> 15;
  h = Math.imul(h, 2246822507);
  h ^= h >>> 13;
  return h >>> 0;
}

function fondoCaratula(titulo, artista) {
  const par = PALETA[numeroDe(titulo + '|' + artista) % PALETA.length];
  return 'linear-gradient(135deg, ' + par[0] + ', ' + par[1] + ')';
}

function caratula(c, clase, etiqueta) {
  const primera = c.titulo.match(/[\p{L}\p{N}]/u);
  const letra = primera ? primera[0].toUpperCase() : '♪';
  const tag = etiqueta || 'div';
  const extra = tag === 'button' ? ' data-id="' + c.id + '" aria-label="Ver ' + escapar(c.titulo) + '"' : ' aria-hidden="true"';
  return '<' + tag + ' class="caratula ' + (clase || '') + '" style="background:' + fondoCaratula(c.titulo, c.artista) + '"' + extra + '>' +
    '<span class="inicial">' + escapar(letra) + '</span><svg><use href="#i-nota"/></svg></' + tag + '>';
}

function insignia(idioma) {
  return '<span class="insignia">' + (idioma === 'es' ? 'ES' : 'EN') + '</span>';
}

function mini(c) {
  return '<button class="mini" data-id="' + c.id + '">' + caratula(c, 'chica') +
    '<span><div class="mini-titulo">' + escapar(c.titulo) + '</div>' +
    '<div class="mini-artista">' + escapar(c.artista) + ' · ' + Math.round(c.coseno * 100) + '% similar</div></span></button>';
}

// Para resaltar en el fragmento las palabras que coinciden con las raices de la consulta
function normalizarPalabra(palabra) {
  return palabra.toLowerCase()
    .replace(/ñ/g, '\u0001')
    .normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/\u0001/g, 'ñ')
    .replace(/[^a-z0-9ñ]/g, '');
}

function normalizarTexto(texto) {
  return texto.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
}

function resaltar(linea, raices) {
  return linea.split(/(\s+)/).map((pedazo) => {
    const limpia = normalizarPalabra(pedazo);
    const coincide = limpia.length > 1 && raices.some((r) => r.length > 1 && (limpia === r || (r.length >= 3 && limpia.startsWith(r))));
    return coincide ? '<mark>' + escapar(pedazo) + '</mark>' : escapar(pedazo);
  }).join('');
}

function vacio(titulo, texto) {
  return '<div class="vacio"><div class="burbuja"><svg><use href="#i-nota"/></svg></div>' +
    '<h3>' + escapar(titulo) + '</h3><p>' + escapar(texto) + '</p></div>';
}

// ================================================================ tema claro / oscuro

document.querySelectorAll('[data-cambiar-tema]').forEach((boton) => {
  boton.addEventListener('click', () => {
    const nuevo = document.documentElement.dataset.tema === 'oscuro' ? 'claro' : 'oscuro';
    document.documentElement.dataset.tema = nuevo;
    localStorage.setItem('tema', nuevo);
  });
});

// ================================================================ estado del modelo

async function cargarEstado() {
  try {
    const e = await api('/api/estado');
    $('cifra-canciones').textContent = e.canciones;
    $('num-es').textContent = e.espanol;
    $('num-en').textContent = e.ingles;
    $('num-terminos').textContent = e.terminos.toLocaleString('es');
    $('barra-es').style.width = (e.canciones ? (e.espanol / e.canciones) * 100 : 50) + '%';
  } catch (error) {
    $('cifra-canciones').textContent = '—';
  }
}

// ================================================================ navegacion

function mostrarVista(nombre) {
  document.querySelectorAll('[data-vista]').forEach((b) => b.classList.toggle('activo', b.dataset.vista === nombre));
  document.querySelectorAll('.vista').forEach((v) => v.classList.toggle('activa', v.id === 'vista-' + nombre));
  window.scrollTo({ top: 0, behavior: 'smooth' });
  if (nombre === 'catalogo') cargarCatalogo();
}

document.querySelectorAll('[data-vista]').forEach((b) => b.addEventListener('click', () => mostrarVista(b.dataset.vista)));
document.querySelectorAll('[data-ir]').forEach((b) => b.addEventListener('click', (evento) => {
  evento.preventDefault();
  mostrarVista(b.dataset.ir);
}));

// ================================================================ buscar

$('form-buscar').addEventListener('submit', (evento) => {
  evento.preventDefault();
  buscar($('consulta').value);
});

$('consulta').addEventListener('input', () => {
  if ($('consulta').value.trim() === '') {
    $('portada').classList.remove('compacta');
    $('resultados').innerHTML = '';
    $('info-busqueda').innerHTML = '';
  }
});

$('sugerencias').addEventListener('click', (evento) => {
  const chip = evento.target.closest('.chip');
  if (!chip) return;
  $('consulta').value = chip.textContent;
  buscar(chip.textContent);
});

async function buscar(consulta) {
  consulta = consulta.trim();
  if (!consulta) return;
  $('portada').classList.add('compacta');
  $('info-busqueda').innerHTML = 'Buscando canciones…';
  $('resultados').innerHTML = '<div class="esqueleto"></div><div class="esqueleto"></div><div class="esqueleto"></div>';
  try {
    const datos = await api('/api/buscar?q=' + encodeURIComponent(consulta));
    dibujarResultados(datos);
  } catch (error) {
    $('resultados').innerHTML = '';
    $('info-busqueda').innerHTML = '';
    avisar(error.message, true);
  }
}

function dibujarResultados(datos) {
  const raices = datos.raices;
  const n = datos.resultados.length;

  $('info-busqueda').innerHTML = '<strong>' + (n === 1 ? '1 canción' : n + ' canciones') + '</strong>' +
    '<span>en ' + datos.milisegundos + ' ms · términos buscados:</span>' +
    (raices.length ? raices.map((r) => '<span class="raiz">' + escapar(r) + '</span>').join('') : '<span>ninguno</span>');

  if (n === 0) {
    $('resultados').innerHTML = vacio('No encontramos coincidencias', 'Prueba con otro verso, el título o el nombre del artista.');
    return;
  }

  $('resultados').innerHTML = datos.resultados.map((c, i) => {
    const fragmento = c.fragmento.map((l) => resaltar(l, raices)).join('<br>');
    const similares = c.recomendaciones.length
      ? c.recomendaciones.map(mini).join('')
      : '<p class="mini-artista">Sin recomendaciones</p>';

    return '<article class="resultado" style="animation-delay:' + (i * 40) + 'ms">' +
      '<div class="resultado-principal">' +
        '<div class="puesto">' + (i + 1) + '</div>' +
        caratula(c, '', 'button') +
        '<div>' +
          '<button class="cancion-titulo" data-id="' + c.id + '">' + escapar(c.titulo) + '</button>' + insignia(c.idioma) +
          '<div class="cancion-artista">' + escapar(c.artista) + (c.album ? '<span class="album"> · ' + escapar(c.album) + '</span>' : '') + '</div>' +
          '<div class="puntaje" title="0.7 · coseno de la letra + 0.3 · coseno del título y artista">' +
            '<div class="puntaje-barra"><span style="width:' + Math.max(4, Math.round(c.coseno * 100)) + '%"></span></div>' +
            '<span>Similitud <b>' + Math.round(c.coseno * 100) + '%</b></span>' +
            '<span>letra ' + c.coseno_letra.toFixed(3) + ' · título ' + c.coseno_titulo.toFixed(3) + '</span>' +
          '</div>' +
        '</div>' +
        '<blockquote class="fragmento">' + fragmento + '</blockquote>' +
      '</div>' +
      '<aside class="similares-panel">' +
        '<p class="similares-titulo"><svg><use href="#i-chispa"/></svg>Si te gusta, prueba</p>' +
        '<div class="similares-lista">' + similares + '</div>' +
      '</aside>' +
    '</article>';
  }).join('');
}

// Clic en cualquier cancion (titulo, caratula, recomendacion o tarjeta) abre su letra
document.addEventListener('click', (evento) => {
  if (evento.target.closest('[data-borrar]')) return;
  const elemento = evento.target.closest('[data-id]');
  if (elemento) abrirCancion(Number(elemento.dataset.id));
});
document.addEventListener('keydown', (evento) => {
  if (evento.key === 'Enter' && evento.target.matches('.tarjeta')) abrirCancion(Number(evento.target.dataset.id));
});

// ================================================================ microfono
// Usa el reconocimiento de voz del navegador (Web Speech API, Chrome y Edge).

const Reconocimiento = window.SpeechRecognition || window.webkitSpeechRecognition;
let reconocedor = null;

$('microfono').addEventListener('click', () => {
  if (!Reconocimiento) {
    avisar('Tu navegador no tiene reconocimiento de voz. Usa Chrome o Edge.', true);
    return;
  }
  if (reconocedor) { reconocedor.stop(); return; }

  reconocedor = new Reconocimiento();
  reconocedor.lang = $('idioma-voz').value;
  reconocedor.interimResults = true;
  reconocedor.continuous = false;

  reconocedor.onresult = (evento) => {
    let texto = '';
    for (let i = 0; i < evento.results.length; i++) texto += evento.results[i][0].transcript;
    $('consulta').value = texto;
  };
  reconocedor.onerror = (evento) => {
    const mensajes = { 'not-allowed': 'Permite el uso del micrófono para buscar por voz.', 'no-speech': 'No escuchamos nada. Intenta de nuevo.' };
    avisar(mensajes[evento.error] || 'Micrófono: ' + evento.error, true);
  };
  reconocedor.onend = () => {
    $('microfono').classList.remove('grabando');
    $('escuchando').hidden = true;
    reconocedor = null;
    buscar($('consulta').value);
  };

  $('microfono').classList.add('grabando');
  $('escuchando').hidden = false;
  reconocedor.start();
});

// ================================================================ biblioteca

async function cargarCatalogo() {
  if (catalogo.length === 0) $('lista-canciones').innerHTML = '<div class="esqueleto"></div>'.repeat(6);
  try {
    catalogo = await api('/api/canciones');
    dibujarCatalogo();
  } catch (error) {
    avisar(error.message, true);
  }
}

function dibujarCatalogo() {
  const texto = normalizarTexto($('filtro').value.trim());
  const orden = $('orden').value;

  const lista = catalogo.filter((c) => {
    if (idiomaFiltro && c.idioma !== idiomaFiltro) return false;
    return !texto || normalizarTexto(c.titulo + ' ' + c.artista).includes(texto);
  });

  lista.sort((a, b) => (orden === 'id' ? b.id - a.id : a[orden].localeCompare(b[orden], 'es')));

  $('cuenta-catalogo').textContent = lista.length === catalogo.length
    ? catalogo.length + ' canciones · toca una para ver su letra'
    : lista.length + ' de ' + catalogo.length + ' canciones';

  if (lista.length === 0) {
    $('lista-canciones').innerHTML = vacio('Nada por aquí', 'Ninguna canción coincide con el filtro.');
    return;
  }

  $('lista-canciones').innerHTML = lista.map((c) =>
    '<div class="tarjeta" role="button" tabindex="0" data-id="' + c.id + '">' +
      caratula(c) + insignia(c.idioma) +
      '<button class="tarjeta-borrar" data-borrar="' + c.id + '" aria-label="Borrar ' + escapar(c.titulo) + '" title="Borrar"><svg><use href="#i-basura"/></svg></button>' +
      '<div class="tarjeta-titulo">' + escapar(c.titulo) + '</div>' +
      '<div class="tarjeta-artista">' + escapar(c.artista) + '</div>' +
    '</div>').join('');
}

$('filtro').addEventListener('input', dibujarCatalogo);
$('orden').addEventListener('change', dibujarCatalogo);
$('filtro-idioma').addEventListener('click', (evento) => {
  const boton = evento.target.closest('.segmento');
  if (!boton) return;
  idiomaFiltro = boton.dataset.idioma;
  document.querySelectorAll('.segmento').forEach((b) => b.classList.toggle('activo', b === boton));
  dibujarCatalogo();
});

$('lista-canciones').addEventListener('click', (evento) => {
  const boton = evento.target.closest('[data-borrar]');
  if (!boton) return;
  const cancion = catalogo.find((c) => c.id === Number(boton.dataset.borrar));
  borrarCancion(cancion.id, cancion.titulo);
});

async function borrarCancion(id, titulo) {
  if (!confirm('¿Quitar «' + titulo + '» de la biblioteca?')) return;
  try {
    await api('/api/canciones/' + id, { method: 'DELETE' });
    avisar('Se quitó «' + titulo + '» de la biblioteca');
    cerrarModal();
    catalogo = catalogo.filter((c) => c.id !== id);
    dibujarCatalogo();
    cargarEstado();
  } catch (error) {
    avisar(error.message, true);
  }
}

// ================================================================ ventana de la cancion

async function abrirCancion(id) {
  try {
    const c = await api('/api/canciones/' + id);
    const similares = c.similares.map(mini).join('') || '<p class="mini-artista">Ninguna</p>';

    $('contenido-modal').innerHTML =
      '<div class="modal-cabecera" style="background:' + fondoCaratula(c.titulo, c.artista) + '">' +
        caratula(c) +
        '<div><div class="tipo">Canción ' + insignia(c.idioma) + '</div>' +
        '<h2 id="titulo-modal">' + escapar(c.titulo) + '</h2>' +
        '<div>' + escapar(c.artista) + (c.album ? ' · ' + escapar(c.album) : '') + '</div></div>' +
      '</div>' +
      '<div class="modal-cuerpo">' +
        '<pre class="letra">' + escapar(c.letra) + '</pre>' +
        '<div class="modal-lado"><h4>Más parecidas</h4>' + similares +
          '<div class="modal-acciones"><button class="boton-peligro" id="borrar-modal"><svg><use href="#i-basura"/></svg>Quitar de la biblioteca</button></div>' +
        '</div>' +
      '</div>';

    $('borrar-modal').addEventListener('click', () => borrarCancion(c.id, c.titulo));
    $('modal').hidden = false;
    $('modal').querySelector('.modal').scrollTop = 0;
    document.body.style.overflow = 'hidden';
  } catch (error) {
    avisar(error.message, true);
  }
}

function cerrarModal() {
  $('modal').hidden = true;
  document.body.style.overflow = '';
}
$('cerrar-modal').addEventListener('click', cerrarModal);
$('modal').addEventListener('click', (evento) => { if (evento.target === $('modal')) cerrarModal(); });
document.addEventListener('keydown', (evento) => { if (evento.key === 'Escape') cerrarModal(); });

// ================================================================ agregar

let candidatos = [];

$('form-lrclib').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const consulta = $('consulta-lrclib').value.trim();
  if (!consulta) return;
  $('resultados-lrclib').innerHTML = '<p class="cargando-texto">Buscando en LRCLIB…</p>';
  try {
    candidatos = await api('/api/lrclib?q=' + encodeURIComponent(consulta));
    dibujarCandidatos();
  } catch (error) {
    $('resultados-lrclib').innerHTML = '';
    avisar(error.message, true);
  }
});

function dibujarCandidatos() {
  if (candidatos.length === 0) {
    $('resultados-lrclib').innerHTML = '<p class="cargando-texto">No encontramos canciones con letra. Prueba con el artista y el título.</p>';
    return;
  }
  $('resultados-lrclib').innerHTML = candidatos.map((c, i) =>
    '<div class="candidato">' + caratula(c, 'chica') +
      '<div style="min-width:0"><div class="candidato-titulo">' + escapar(c.titulo) + '</div>' +
      '<div class="candidato-detalle">' + escapar(c.artista) + ' · <i>' + escapar(c.inicio) + '</i></div></div>' +
      (c.en_catalogo
        ? '<button class="boton-secundario listo" disabled><svg><use href="#i-check"/></svg>Agregada</button>'
        : '<button class="boton-secundario" data-candidato="' + i + '"><svg><use href="#i-mas"/></svg>Agregar</button>') +
    '</div>').join('');
}

$('resultados-lrclib').addEventListener('click', async (evento) => {
  const boton = evento.target.closest('[data-candidato]');
  if (!boton) return;
  const c = candidatos[Number(boton.dataset.candidato)];
  boton.disabled = true;
  try {
    await agregar({ titulo: c.titulo, artista: c.artista, album: c.album, letra: c.letra });
    c.en_catalogo = true;
    dibujarCandidatos();
  } catch (error) {
    boton.disabled = false;
  }
});

$('form-agregar').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const formulario = evento.target;
  const boton = formulario.querySelector('button[type="submit"]');
  const datos = Object.fromEntries(new FormData(formulario));
  boton.disabled = true;
  boton.innerHTML = '<span class="girando"></span>' + (datos.letra.trim() ? 'Agregando…' : 'Buscando la letra…');
  try {
    await agregar(datos);
    formulario.reset();
  } catch (error) { /* el aviso ya se mostro */ }
  boton.disabled = false;
  boton.textContent = 'Agregar a la biblioteca';
});

async function agregar(datos) {
  try {
    const nueva = await api('/api/canciones', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(datos),
    });
    avisar('«' + nueva.titulo + '» ya está en tu biblioteca');
    catalogo = [];
    cargarEstado();
    return nueva;
  } catch (error) {
    avisar(error.message, true);
    throw error;
  }
}

// ================================================================ inicio
cargarEstado();
