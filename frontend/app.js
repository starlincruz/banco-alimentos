/* Banco de Alimentos del Norte — Interfaz (login y módulos).
   Todos los datos vienen del objeto API, definido en api.js, que habla con el backend. */

const DIAS_ALERTA = 30; // igual que la vista v_proximos_a_vencer de la base de datos

/* ---------- Fechas ---------- */
const hoy = new Date(); hoy.setHours(0, 0, 0, 0);
const aISO = d => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const enDias = n => { const d = new Date(hoy); d.setDate(d.getDate() + n); return aISO(d); };
const diasHasta = iso => Math.round((new Date(iso.slice(0, 10) + 'T00:00:00') - hoy) / 86400000);
const fecha = iso => new Date(iso.slice(0, 10) + 'T00:00:00').toLocaleDateString('es-DO');



/* ---------- Módulos del menú y sus pantallas ----------
   Los módulos con "campos" se dibujan solos (tabla + formulario). Para añadir o quitar una columna o un
   campo, edita su lista. cols = [título, campo o función, ¿html?]; campos = campos del formulario. */
const AO = ['administrador', 'operador'], TODOS = [...AO, 'consulta'];
const MOTIVOS = { merma: 'Merma', dano: 'Daño', vencimiento: 'Vencimiento' };
const insignia = (ok, si, no) => `<span class="badge ${ok ? 'text-bg-success' : 'text-bg-secondary'}">${ok ? si : no}</span>`;
const nom = (cat, idk, id, campo = 'nombre') => ((CAT[cat] || []).find(x => x[idk] == id) || {})[campo] || '—';
const medida = (n, u) => `${n} ${u === 'unidad' && n !== 1 ? 'unidades' : u}`;
const opcionesLote = () => CAT.lotes.filter(l => l.cantidad_disponible > 0)
  .map(l => [l.id_lote, `${l.codigo_lote} · ${l.producto} · vence ${fecha(l.fecha_vencimiento)} · ${medida(l.cantidad_disponible, l.unidad_medida)}`]);
const opcionesEntrega = () => CAT.productos.filter(p => p.disponible > 0)
  .map(p => [p.id_producto, `${p.nombre} · ${medida(p.disponible, p.unidad_medida)} sin vencer`]);
const ACTIVO = { k: 'activo', t: 'Activo', tipo: 'checkbox' };
const TEL = { k: 'telefono', t: 'Teléfono', tipo: 'tel' };
const CORREO = { k: 'correo', t: 'Correo', tipo: 'email' };
const NOTA_DATOS = 'Antes de registrar datos personales, informa a la persona para qué se usarán y obtén su consentimiento. <a href="privacidad.html" target="_blank">Aviso de privacidad</a>';
const ESTADO = ['Estado', r => insignia(r.activo, 'Activo', 'Inactivo'), 1];
const HOY = () => aISO(hoy);

const MODULOS = [
  { id: 'inventario', nombre: 'Inventario', roles: TODOS, vista: 'inventario' },

  { id: 'donaciones', nombre: 'Donaciones', roles: AO, pk: 'id_donacion', nuevo: 'Nueva donación', soloCrear: 1,
    cols: [['Fecha', r => fecha(r.fecha_recepcion)], ['Donante', r => nom('donantes', 'id_donante', r.id_donante)],
      ['Productos', r => r.lotes.map(l => nom('productos', 'id_producto', l.id_producto)).join(', ')], ['Registró', 'registrado_por']],
    campos: [
      { k: 'id_donante', t: 'Donante', tipo: 'select', op: () => CAT.donantes.filter(d => d.activo).map(d => [d.id_donante, d.nombre]) },
      { k: 'fecha_recepcion', t: 'Fecha de recepción', tipo: 'date', req: 1, def: HOY },
      { k: 'observaciones', t: 'Observaciones', tipo: 'textarea' },
      { k: 'lotes', t: 'Productos recibidos (un lote por línea)', tipo: 'lineas', campos: [
        { k: 'id_producto', t: 'Producto', tipo: 'select', op: () => CAT.productos.map(p => [p.id_producto, p.nombre + ' (' + p.unidad_medida + ')']) },
        { k: 'codigo_lote', t: 'Código de lote', req: 1 },
        { k: 'fecha_vencimiento', t: 'Vence', tipo: 'date', req: 1 },
        { k: 'cantidad', t: 'Cantidad', tipo: 'number', req: 1 },
        { k: 'ubicacion', t: 'Ubicación' }] }] },

  { id: 'entregas', nombre: 'Entregas', roles: AO, pk: 'id_entrega', nuevo: 'Nueva entrega', soloCrear: 1,
    cols: [['Fecha', r => fecha(r.fecha_entrega)], ['Organización', r => nom('organizaciones', 'id_organizacion', r.id_organizacion)],
      ['Lotes entregados', r => r.detalle.map(d => nom('lotes', 'id_lote', d.id_lote, 'codigo_lote') + ' (' + d.cantidad + ')').join(', ')], ['Registró', 'registrado_por']],
    campos: [
      { k: 'id_organizacion', t: 'Organización', tipo: 'select', op: () => CAT.organizaciones.filter(o => o.activo).map(o => [o.id_organizacion, o.nombre]) },
      { k: 'fecha_entrega', t: 'Fecha de entrega', tipo: 'date', req: 1, def: HOY },
      { k: 'detalle', t: 'Productos a entregar', tipo: 'lineas', ayuda: 'El sistema toma primero los lotes que vencen antes (FEFO) y nunca los vencidos.', campos: [
        { k: 'id_producto', t: 'Producto', tipo: 'select', op: opcionesEntrega },
        { k: 'cantidad', t: 'Cantidad', tipo: 'number', req: 1 }] }] },

  { id: 'ajustes', nombre: 'Ajustes', roles: AO, pk: 'id_ajuste', nuevo: 'Nuevo ajuste', soloCrear: 1,
    cols: [['Fecha', r => fecha(r.fecha)], ['Lote', r => nom('lotes', 'id_lote', r.id_lote, 'codigo_lote')],
      ['Motivo', r => MOTIVOS[r.motivo]], ['Cantidad', 'cantidad'], ['Descripción', 'descripcion'], ['Registró', 'registrado_por']],
    campos: [
      { k: 'id_lote', t: 'Lote', tipo: 'select', op: opcionesLote },
      { k: 'motivo', t: 'Motivo', tipo: 'select', op: () => Object.entries(MOTIVOS) },
      { k: 'cantidad', t: 'Cantidad a dar de baja', tipo: 'number', req: 1 },
      { k: 'descripcion', t: 'Descripción', tipo: 'textarea' }] },
      
  { id: 'donantes', nombre: 'Donantes', roles: AO, pk: 'id_donante', nuevo: 'Nuevo donante', nota: NOTA_DATOS,
    cols: [['Nombre', 'nombre'], ['Tipo', 'tipo'], ['Teléfono', 'telefono'], ['Correo', 'correo'], ESTADO],
    campos: [{ k: 'nombre', t: 'Nombre', req: 1 }, { k: 'tipo', t: 'Tipo', tipo: 'select', op: () => ['empresa', 'persona', 'tienda'] }, TEL, CORREO, ACTIVO] },

  { id: 'organizaciones', nombre: 'Organizaciones', roles: AO, pk: 'id_organizacion', nuevo: 'Nueva organización', nota: NOTA_DATOS,
    cols: [['Nombre', 'nombre'], ['Contacto', 'contacto'], ['Teléfono', 'telefono'], ['Correo', 'correo'], ESTADO],
    campos: [{ k: 'nombre', t: 'Nombre', req: 1 }, { k: 'contacto', t: 'Persona de contacto' }, TEL, CORREO, ACTIVO] },

  { id: 'productos', nombre: 'Productos', roles: AO, pk: 'id_producto', nuevo: 'Nuevo producto',
    cols: [['Nombre', 'nombre'], ['Categoría', 'categoria'], ['Unidad', 'unidad_medida'], ['Sin vencer', 'disponible'], ['Mínimo', 'stock_minimo']],
    campos: [{ k: 'nombre', t: 'Nombre', req: 1 }, { k: 'categoria', t: 'Categoría' },
      { k: 'unidad_medida', t: 'Unidad de medida', tipo: 'select', op: () => ['kg', 'lb', 'L', 'unidad'] },
      { k: 'stock_minimo', t: 'Existencia mínima', tipo: 'number', min: 0, req: 1, def: () => 0, ayuda: 'Por debajo de esta cantidad, el producto aparece como existencia baja. Con 0 no se avisa.' }] },

  { id: 'reportes', nombre: 'Reportes', roles: TODOS, vista: 'reportes' },
  
  { id: 'usuarios', nombre: 'Usuarios', roles: ['administrador'], pk: 'id_usuario', nuevo: 'Nuevo usuario',
    cols: [['Nombre', 'nombre'], ['Correo', 'correo'], ['Rol', 'rol'], ESTADO],
    campos: [{ k: 'nombre', t: 'Nombre', req: 1 }, { ...CORREO, req: 1 }, { k: 'rol', t: 'Rol', tipo: 'select', op: () => CAT.roles },
      { k: 'clave', t: 'Contraseña', tipo: 'password', req: 'crear', ayuda: 'Mínimo 8 caracteres. Al editar, déjala vacía para no cambiarla.' }, ACTIVO] }
];

/* ---------- Utilidades ---------- */
const $ = id => document.getElementById(id);
const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

let lotes = [], visibles = [], sesionActual = null, CAT = {}, modulo = null, editandoId = null;

function estadoLote(l) {
  const dias = diasHasta(l.fecha_vencimiento);
  if (dias < 0)            return { clave: 'vencido',    texto: 'Vencido',    clase: 'text-bg-danger',  dias };
  if (dias <= DIAS_ALERTA) return { clave: 'por-vencer', texto: 'Por vencer', clase: 'text-bg-warning', dias };
  return                          { clave: 'vigente',    texto: 'Vigente',    clase: 'text-bg-success', dias };
}

/* ---------- Pantallas ---------- */
function cerrarSesion() {
  sesionActual = null;
  const modal = bootstrap.Modal.getInstance($('modal-form'));
  if (modal) modal.hide();
  mostrarLogin();
}

function mostrarLogin() {
  $('vista-app').hidden = true;
  $('vista-login').hidden = false;
  $('correo').focus();
}

async function mostrarApp(sesion) {
  sesionActual = sesion;
  $('vista-login').hidden = true;
  $('vista-app').hidden = false;
  $('usuario-actual').textContent = sesion.nombre + ' (' + sesion.rol + ')';
  $('lista-menu').innerHTML = MODULOS.filter(m => m.roles.includes(sesion.rol))
    .map(m => `<li class="nav-item"><a class="nav-link" href="#${m.id}" data-modulo="${m.id}">${m.nombre}</a></li>`).join('');
  irA('inventario');
}

// Catálogos que usan los formularios y las tablas (listas desplegables, nombres, lotes)
async function cargarCat() {
  const permitidos = { lotes: TODOS, productos: TODOS, donantes: AO, organizaciones: AO, roles: ['administrador'] };
  await Promise.all(Object.entries(permitidos).map(async ([k, roles]) => {
    CAT[k] = roles.includes(sesionActual?.rol) ? await API.listar(k).catch(() => []) : [];
  }));
}

async function irA(id) {
  modulo = MODULOS.find(m => m.id === id);
  await cargarCat();
  for (const v of ['inventario', 'reportes', 'modulo']) $('seccion-' + v).hidden = v !== (modulo.vista || 'modulo');
  document.querySelectorAll('[data-modulo]').forEach(a => {
    const activo = a.dataset.modulo === id;
    a.classList.toggle('active', activo);
    if (activo) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  if (modulo.vista === 'inventario') { lotes = CAT.lotes; pintarInventario(); }
  else if (modulo.vista === 'reportes') pintarReporte();
  else await pintarModulo();
  $('contenido').focus();
}

function filaLote(l) {
  const d = l.est.dias;
  const cuando = d < 0 ? `hace ${-d} día${d === -1 ? '' : 's'}` : d === 0 ? 'hoy' : `en ${d} día${d === 1 ? '' : 's'}`;
  return `<tr>
    <th scope="row">${esc(l.codigo_lote)}</th>
    <td>${esc(l.producto)}</td>
    <td class="text-end">${esc(medida(l.cantidad_disponible, l.unidad_medida))} <span class="text-body-secondary">de ${l.cantidad_inicial}</span></td>
    <td>${fecha(l.fecha_vencimiento)} <small class="text-body-secondary">(${cuando})</small></td>
    <td>${esc(l.ubicacion || '—')}</td>
    <td><span class="badge ${l.est.clase}">${l.est.texto}</span></td>
  </tr>`;
}

function pintarInventario() {
  const q = $('buscar').value.trim().toLowerCase();
  const estado = $('filtro-estado').value;
  const todos = lotes
    .filter(l => l.cantidad_disponible > 0)
    .map(l => ({ ...l, est: estadoLote(l) }))
    .sort((a, b) => a.fecha_vencimiento.localeCompare(b.fecha_vencimiento)); // FEFO: primero en vencer, primero en salir
  const contar = c => todos.filter(l => l.est.clave === c).length;

  const bajas = CAT.productos.filter(p => p.disponible < p.stock_minimo);
  $('aviso-bajas').hidden = !bajas.length;
  $('aviso-bajas').innerHTML = '<strong>Existencias bajas:</strong> '
    + bajas.map(p => `${esc(p.nombre)} (${esc(medida(p.disponible, p.unidad_medida))} de un mínimo de ${p.stock_minimo})`).join(', ');

  $('resumen').innerHTML = [
    [todos.length, 'Lotes con existencia', ''],
    [contar('por-vencer'), 'Por vencer en 30 días', 'alerta'],
    [contar('vencido'), 'Vencidos con existencia', 'vencido'],
    [bajas.length, 'Productos con existencia baja', 'alerta']
  ].map(([n, t, c]) => `<div class="col-12 col-sm-6 col-lg-3"><div class="card h-100 dato ${c}"><div class="card-body">
      <p class="fs-2 fw-bold mb-0">${n}</p><p class="mb-0 text-body-secondary">${t}</p></div></div></div>`).join('');

  visibles = todos.filter(l => (!estado || l.est.clave === estado) && (l.producto + ' ' + l.codigo_lote).toLowerCase().includes(q));
  $('tabla-lotes').innerHTML = visibles.length
    ? visibles.map(filaLote).join('')
    : '<tr><td colspan="6" class="text-center py-4">Ningún lote coincide. Cambia la búsqueda o el estado.</td></tr>';
  $('conteo').textContent = 'Mostrando ' + visibles.length + ' de ' + todos.length + ' lotes';
}

/* ---------- Módulos con tabla y formulario (se dibujan a partir de MODULOS) ---------- */
let filas = [], nLinea = 0;
const avisar = m => { $('mod-aviso').textContent = m || ''; $('mod-aviso').hidden = !m; };

async function pintarModulo() {
  const m = modulo;
  $('mod-titulo').textContent = m.nombre;
  $('btn-nuevo').textContent = m.nuevo;
  $('mod-caption').textContent = 'Lista de ' + m.nombre.toLowerCase();
  $('mod-cabecera').innerHTML = m.cols.map(c => `<th scope="col">${c[0]}</th>`).join('')
    + (m.soloCrear ? '' : '<th scope="col" class="text-end">Acciones</th>');
  try { filas = await API.listar(m.id); avisar(''); } catch (ex) { filas = []; avisar(ex.message); }
  $('mod-cuerpo').innerHTML = filas.length ? filas.map(r => '<tr>' + m.cols.map((c, i) => {
    const v = typeof c[1] === 'function' ? c[1](r) : r[c[1]];
    const t = c[2] ? v : esc(v ?? '—');
    return i ? `<td>${t}</td>` : `<th scope="row">${t}</th>`;
  }).join('') + (m.soloCrear ? '' : `<td class="text-end text-nowrap">
      <button class="btn btn-sm btn-outline-primary" type="button" data-editar="${r[m.pk]}">Editar<span class="visually-hidden"> ${esc(r.nombre)}</span></button>
      <button class="btn btn-sm btn-outline-danger" type="button" data-eliminar="${r[m.pk]}">Eliminar<span class="visually-hidden"> ${esc(r.nombre)}</span></button></td>`) + '</tr>').join('')
    : `<tr><td colspan="${m.cols.length + 1}" class="text-center py-4">Todavía no hay registros. Usa el botón «${m.nuevo}».</td></tr>`;
}

function controlHTML(c, v, id) {
  const req = c.req === 1 || (c.req === 'crear' && !editandoId) ? ' required' : '';
  const base = `id="${id}" data-k="${c.k}"${req}${c.ayuda ? ` aria-describedby="${id}-ayuda"` : ''}`;
  if (c.tipo === 'select') return `<select class="form-select" ${base}>${c.op().map(o => Array.isArray(o) ? o : [o, o])
    .map(([a, b]) => `<option value="${esc(a)}"${a == v ? ' selected' : ''}>${esc(b)}</option>`).join('')}</select>`;
  if (c.tipo === 'textarea') return `<textarea class="form-control" rows="2" ${base}>${esc(v ?? '')}</textarea>`;
  return `<input class="form-control" type="${c.tipo || 'text'}" value="${esc(v ?? '')}" ${base}`
    + (c.tipo === 'number' ? ` min="${c.min ?? 0.01}" step="0.01"` : c.tipo === 'password' ? ' autocomplete="new-password" minlength="8"' : '') + '>';
}

function campoHTML(c, v, id) {
  if (c.tipo === 'checkbox') return `<div class="form-check mb-3"><input class="form-check-input" type="checkbox" id="${id}" data-k="${c.k}"${v ? ' checked' : ''}><label class="form-check-label" for="${id}">${c.t}</label></div>`;
  const ayuda = c.ayuda ? `<div class="form-text" id="${id}-ayuda">${c.ayuda}</div>` : '';
  if (c.tipo === 'lineas') return `<fieldset class="mb-3"><legend class="fs-6 fw-semibold">${c.t}</legend>${ayuda}
    <div id="lineas-${c.k}">${(v && v.length ? v : [{}]).map(f => lineaHTML(c, f)).join('')}</div>
    <button type="button" class="btn btn-outline-primary btn-sm" data-agregar="${c.k}">Agregar línea</button></fieldset>`;
  return `<div class="mb-3"><label class="form-label" for="${id}">${c.t}</label>${controlHTML(c, v, id)}${ayuda}</div>`;
}

function lineaHTML(c, f) {
  const n = nLinea++;
  return '<div class="row g-2 mb-2 align-items-end linea">' + c.campos.map(s =>
    `<div class="col-12 col-md"><label class="form-label small mb-1" for="${c.k}-${n}-${s.k}">${s.t}</label>${controlHTML(s, f[s.k], c.k + '-' + n + '-' + s.k)}</div>`).join('')
    + '<div class="col-12 col-md-auto"><button type="button" class="btn btn-outline-danger btn-sm" data-quitar>Quitar<span class="visually-hidden"> línea</span></button></div></div>';
}

function abrirFormulario(fila) {
  editandoId = fila ? fila[modulo.pk] : null;
  $('modal-titulo').textContent = fila ? modulo.nuevo.replace(/^Nuev[oa]/, 'Editar') : modulo.nuevo;
  $('modal-campos').innerHTML = (modulo.nota ? `<p class="small text-body-secondary">${modulo.nota}</p>` : '') + modulo.campos.map(c =>
    campoHTML(c, fila ? fila[c.k] : c.def ? c.def() : c.tipo === 'checkbox' ? true : '', 'f-' + c.k)).join('');
  $('modal-error').hidden = true;
  bootstrap.Modal.getOrCreateInstance($('modal-form')).show();
}

const valor = el => el.type === 'checkbox' ? el.checked : el.type === 'number' || /^id_/.test(el.dataset.k) ? Number(el.value) : el.value.trim();
function leerFormulario() {
  const d = {};
  for (const c of modulo.campos) {
    if (c.tipo === 'lineas') d[c.k] = [...$('lineas-' + c.k).children].map(f => Object.fromEntries([...f.querySelectorAll('[data-k]')].map(el => [el.dataset.k, valor(el)])));
    else d[c.k] = valor($('f-' + c.k));
    if (c.tipo === 'password' && !d[c.k]) delete d[c.k];
  }
  return d;
}

$('lista-menu').addEventListener('click', e => {
  const a = e.target.closest('[data-modulo]');
  if (a) { e.preventDefault(); irA(a.dataset.modulo); }
});
$('btn-nuevo').addEventListener('click', () => abrirFormulario(null));
$('modal-form').addEventListener('shown.bs.modal', () => { const c = $('modal-campos').querySelector('input, select, textarea'); if (c) c.focus(); });
$('modal-campos').addEventListener('click', e => {
  const q = e.target.closest('[data-quitar]'), a = e.target.closest('[data-agregar]');
  if (q && q.closest('[id^="lineas-"]').children.length > 1) q.closest('.linea').remove();
  if (a) { const c = modulo.campos.find(x => x.k === a.dataset.agregar); $('lineas-' + c.k).insertAdjacentHTML('beforeend', lineaHTML(c, {})); }
});
$('form-modal').addEventListener('submit', async e => {
  e.preventDefault();
  try {
    await API.guardar(modulo.id, leerFormulario(), editandoId);
    bootstrap.Modal.getInstance($('modal-form')).hide();
    await cargarCat(); await pintarModulo();
  } catch (ex) { $('modal-error').textContent = ex.message; $('modal-error').hidden = false; }
});
$('mod-cuerpo').addEventListener('click', async e => {
  const ed = e.target.closest('[data-editar]'), el = e.target.closest('[data-eliminar]');
  if (ed) abrirFormulario(filas.find(r => r[modulo.pk] == ed.dataset.editar));
  if (el && confirm('¿Eliminar este registro? Esta acción no se puede deshacer.')) {
    try { await API.eliminar(modulo.id, el.dataset.eliminar); await cargarCat(); await pintarModulo(); } catch (ex) { avisar(ex.message); }
  }
});

/* ---------- Reportes (RF-08, RF-09) ---------- */
const REPORTES = {
  donaciones: [['Fecha', 'fecha'], ['Donante', 'donante'], ['Producto', 'producto'], ['Cantidad', 'cantidad'], ['Unidad', 'unidad_medida']],
  entregas: [['Fecha', 'fecha'], ['Organización', 'organizacion'], ['Lote', 'codigo_lote'], ['Producto', 'producto'], ['Cantidad', 'cantidad']],
  vencimientos: [['Vence', 'fecha'], ['Lote', 'codigo_lote'], ['Producto', 'producto'], ['Disponible', 'cantidad'], ['Unidad', 'unidad_medida']]
};
let reporte = [];
async function pintarReporte() {
  const tipo = $('r-tipo').value, cols = REPORTES[tipo];
  $('r-cabecera').innerHTML = cols.map(c => `<th scope="col">${c[0]}</th>`).join('');
  try { reporte = await API.reporte(tipo, $('r-desde').value, $('r-hasta').value); } catch (ex) { reporte = []; }
  $('r-cuerpo').innerHTML = reporte.length
    ? reporte.map(f => '<tr>' + cols.map(c => `<td>${esc(c[1] === 'fecha' ? fecha(f.fecha) : f[c[1]] ?? '')}</td>`).join('') + '</tr>').join('')
    : `<tr><td colspan="${cols.length}" class="text-center py-4">No hay datos para ese período.</td></tr>`;
}
['r-tipo', 'r-desde', 'r-hasta'].forEach(id => $(id).addEventListener('change', pintarReporte));

/* ---------- Exportar a CSV (RF-09) ---------- */
function celdaCSV(v) {
  let t = String(v ?? '');
  if (/^[=+\-@]/.test(t) && isNaN(t)) t = "'" + t; // evita que la hoja de cálculo lo ejecute como fórmula
  return '"' + t.replace(/"/g, '""') + '"';
}
function descargarCSV(nombre, encabezados, datos) {
  const texto = [encabezados, ...datos].map(f => f.map(celdaCSV).join(',')).join('\r\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['\ufeff' + texto], { type: 'text/csv;charset=utf-8' }));
  a.download = nombre + '.csv';
  a.click();
  URL.revokeObjectURL(a.href);
}
$('btn-csv').addEventListener('click', () => {
  const cols = REPORTES[$('r-tipo').value];
  descargarCSV('reporte-' + $('r-tipo').value, cols.map(c => c[0]), reporte.map(f => cols.map(c => f[c[1]])));
});
$('btn-csv-lotes').addEventListener('click', () => descargarCSV('inventario',
  ['Lote', 'Producto', 'Disponible', 'Recibido', 'Unidad', 'Vencimiento', 'Ubicación', 'Estado'],
  visibles.map(l => [l.codigo_lote, l.producto, l.cantidad_disponible, l.cantidad_inicial, l.unidad_medida,
    l.fecha_vencimiento, l.ubicacion, l.est.texto])));
$('btn-csv-modulo').addEventListener('click', () => descargarCSV(modulo.id, modulo.cols.map(c => c[0]),
  filas.map(f => modulo.cols.map(c => {
    const v = typeof c[1] === 'function' ? c[1](f) : f[c[1]];
    return c[2] ? v.replace(/<[^>]*>/g, '') : v; // las columnas con HTML se exportan solo con su texto
  }))));

/* ---------- Eventos ---------- */
$('form-login').addEventListener('submit', async e => {
  e.preventDefault();
  const error = $('error-login');
  error.hidden = true;
  const correo = $('correo').value.trim(), clave = $('clave').value;
  if (!correo || !clave) { error.textContent = 'Escribe tu correo y tu contraseña.'; error.hidden = false; return; }
  try {
    const sesion = await API.login(correo, clave);
    $('clave').value = '';
    mostrarApp(sesion);
  } catch (ex) {
    error.textContent = ex.message; error.hidden = false;
    $('clave').select();
  }
});
$('btn-salir').addEventListener('click', async () => { await API.logout().catch(() => {}); cerrarSesion(); });
$('form-filtros').addEventListener('submit', e => e.preventDefault());
$('buscar').addEventListener('input', pintarInventario);
$('filtro-estado').addEventListener('change', pintarInventario);

/* ---------- Inicio ---------- */
API.sesion().then(mostrarApp, mostrarLogin);
