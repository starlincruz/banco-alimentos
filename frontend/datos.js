/* DATOS DE DEMOSTRACIÓN + acceso a datos (objeto API).
   Para conectar el backend real, reemplaza TODO este archivo por uno con el mismo objeto API (al final hay una
   versión con fetch, comentada). El resto de la aplicación no cambia. Los datos viven en memoria: al recargar la página vuelven al inicio.

   CONTRATO — GET /api/<recurso> devuelve un arreglo con estos campos. Crear: POST /api/<recurso>. Editar: PUT /api/<recurso>/<id>.
   Eliminar: DELETE /api/<recurso>/<id>. Si algo falla, el backend responde {"error": "mensaje en español"}.
   usuarios        id_usuario, nombre, correo, rol (nombre del rol), activo       (POST/PUT también reciben "clave")
   roles           ["administrador", "operador", "consulta"]                       (solo lectura)
   donantes        id_donante, nombre, tipo, telefono, correo, activo
   productos       id_producto, nombre, categoria, unidad_medida
   organizaciones  id_organizacion, nombre, contacto, telefono, correo, activo
   lotes           id_lote, codigo_lote, producto, unidad_medida, fecha_vencimiento, cantidad_inicial, cantidad_disponible, ubicacion  (solo lectura)
   donaciones      id_donacion, id_donante, fecha_recepcion, observaciones, registrado_por, lotes: [{id_producto, codigo_lote, fecha_vencimiento, cantidad, ubicacion}]
   entregas        id_entrega, id_organizacion, fecha_entrega, registrado_por, detalle: [{id_lote, cantidad}]
   ajustes         id_ajuste, id_lote, motivo (merma | dano | vencimiento), cantidad, descripcion, fecha, registrado_por
   reportes        GET /api/reportes/<donaciones|entregas|vencimientos>?desde=AAAA-MM-DD&hasta=AAAA-MM-DD → filas planas (campos en REPORTES de app.js)
   login           POST /api/login {correo, clave} → {nombre, rol, token?}
   Donaciones, entregas y ajustes solo se crean (no se editan ni eliminan). Al crearlos, el backend debe crear los lotes o descontar existencias. */

/* ---------- Datos de demostración (mismos campos que la tabla lote) ---------- */
// [codigo_lote, producto, unidad_medida, días hasta vencer, cantidad_inicial, cantidad_disponible, ubicacion]
const LOTES_DEMO = [
  ['L-0001', 'Arroz',              'kg',     -5,  200,  40, 'Estante A1'],
  ['L-0002', 'Leche en polvo',     'kg',     12,   80,  25, 'Estante B2'],
  ['L-0003', 'Habichuelas rojas',  'lb',     20,  150,  90, 'Estante A2'],
  ['L-0004', 'Pan de molde',       'unidad',  3,  100,  35, 'Refrigerador'],
  ['L-0005', 'Aceite vegetal',     'L',      45,   60,  60, 'Estante C1'],
  ['L-0006', 'Pasta',              'unidad', 120, 300, 210, 'Estante A3'],
  ['L-0007', 'Avena',              'kg',     75,   70,  70, 'Estante B1'],
  ['L-0008', 'Atún en lata',       'unidad', 300, 500, 480, 'Estante C2']
].map((f, i) => ({
  id_lote: i + 1, codigo_lote: f[0], producto: f[1], unidad_medida: f[2],
  fecha_vencimiento: enDias(f[3]), cantidad_inicial: f[4], cantidad_disponible: f[5], ubicacion: f[6]
}));

let sec = 100;
const BD = {
  roles: ['administrador', 'operador', 'consulta'],
  usuarios: [
    { id_usuario: 1, nombre: 'Ana Admin', correo: 'admin@demo.com', rol: 'administrador', activo: true },
    { id_usuario: 2, nombre: 'Omar Operador', correo: 'operador@demo.com', rol: 'operador', activo: true },
    { id_usuario: 3, nombre: 'Carla Consulta', correo: 'consulta@demo.com', rol: 'consulta', activo: true }],
  donantes: [
    { id_donante: 1, nombre: 'Supermercados La Cadena', tipo: 'empresa', telefono: '809-555-0101', correo: 'donaciones@lacadena.example', activo: true },
    { id_donante: 2, nombre: 'María Pérez', tipo: 'persona', telefono: '829-555-0142', correo: 'maria@example.com', activo: true },
    { id_donante: 3, nombre: 'Colmado Don Pepe', tipo: 'tienda', telefono: '849-555-0175', correo: '', activo: false }],
  productos: ['Arroz|Granos|kg', 'Leche en polvo|Lácteos|kg', 'Habichuelas rojas|Granos|lb', 'Pan de molde|Panadería|unidad',
    'Aceite vegetal|Aceites|L', 'Pasta|Granos|unidad', 'Avena|Cereales|kg', 'Atún en lata|Enlatados|unidad']
    .map((t, i) => { const [nombre, categoria, unidad_medida] = t.split('|'); return { id_producto: i + 1, nombre, categoria, unidad_medida }; }),
  organizaciones: [
    { id_organizacion: 1, nombre: 'Hogar de Ancianos San José', contacto: 'Sor Elena Ramírez', telefono: '809-555-0230', correo: 'hogar@example.org', activo: true },
    { id_organizacion: 2, nombre: 'Comedor Comunitario Esperanza', contacto: 'Luis Almonte', telefono: '829-555-0288', correo: 'comedor@example.org', activo: true },
    { id_organizacion: 3, nombre: 'Escuela Nueva Vida', contacto: 'Rosa Núñez', telefono: '849-555-0311', correo: '', activo: true }],
  lotes: LOTES_DEMO,
  donaciones: [
    { id_donacion: 1, id_donante: 1, fecha_recepcion: enDias(-40), observaciones: 'Donación mensual', registrado_por: 'Omar Operador',
      lotes: [{ id_producto: 1, codigo_lote: 'L-0001', fecha_vencimiento: enDias(-5), cantidad: 200, ubicacion: 'Estante A1' },
              { id_producto: 3, codigo_lote: 'L-0003', fecha_vencimiento: enDias(20), cantidad: 150, ubicacion: 'Estante A2' }] },
    { id_donacion: 2, id_donante: 2, fecha_recepcion: enDias(-10), observaciones: '', registrado_por: 'Ana Admin',
      lotes: [{ id_producto: 2, codigo_lote: 'L-0002', fecha_vencimiento: enDias(12), cantidad: 80, ubicacion: 'Estante B2' }] }],
  entregas: [
    { id_entrega: 1, id_organizacion: 1, fecha_entrega: enDias(-3), registrado_por: 'Omar Operador',
      detalle: [{ id_lote: 1, cantidad: 160 }, { id_lote: 3, cantidad: 60 }] }],
  ajustes: [
    { id_ajuste: 1, id_lote: 4, motivo: 'merma', cantidad: 5, descripcion: 'Empaques dañados', fecha: enDias(-2), registrado_por: 'Ana Admin' }]
};

const PK = { usuarios: 'id_usuario', donantes: 'id_donante', productos: 'id_producto', organizaciones: 'id_organizacion',
  donaciones: 'id_donacion', entregas: 'id_entrega', ajustes: 'id_ajuste' };
const HISTORIAL = ['donaciones', 'entregas', 'ajustes'];

// Descuenta existencias; si algún lote no alcanza, no descuenta nada y avisa.
const salida = lineas => {
  lineas.forEach(([id, c]) => {
    const l = BD.lotes.find(x => x.id_lote === id);
    if (c > l.cantidad_disponible) throw new Error('El lote ' + l.codigo_lote + ' solo tiene ' + l.cantidad_disponible + ' ' + l.unidad_medida + ' disponibles.');
  });
  lineas.forEach(([id, c]) => { BD.lotes.find(x => x.id_lote === id).cantidad_disponible -= c; });
};

const API = {
  async login(correo, clave) {
    const u = BD.usuarios.find(x => x.correo === correo.toLowerCase() && x.activo);
    if (!u || clave !== 'demo123') throw new Error('El correo o la contraseña no son correctos.');
    return { nombre: u.nombre, rol: u.rol };
  },
  async listar(rec) {
    const f = BD[rec].slice();
    return structuredClone(HISTORIAL.includes(rec) ? f.reverse() : f); // lo más reciente primero
  },
  async guardar(rec, d, id) {
    d = structuredClone(d); delete d.clave;
    if (rec === 'donaciones') {
      d.lotes.forEach(l => { if (BD.lotes.some(x => x.codigo_lote === l.codigo_lote)) throw new Error('El código de lote ' + l.codigo_lote + ' ya existe.'); });
      d.lotes.forEach(l => {
        const p = BD.productos.find(x => x.id_producto === l.id_producto);
        BD.lotes.push({ id_lote: ++sec, codigo_lote: l.codigo_lote, producto: p.nombre, unidad_medida: p.unidad_medida,
          fecha_vencimiento: l.fecha_vencimiento, cantidad_inicial: l.cantidad, cantidad_disponible: l.cantidad, ubicacion: l.ubicacion });
      });
    }
    if (rec === 'entregas') salida(d.detalle.map(x => [x.id_lote, x.cantidad]));
    if (rec === 'ajustes') salida([[d.id_lote, d.cantidad]]);
    if (id) Object.assign(BD[rec].find(x => x[PK[rec]] == id), d);
    else BD[rec].push({ [PK[rec]]: ++sec, ...d, ...(HISTORIAL.includes(rec) ? { registrado_por: sesionActual.nombre } : {}), ...(rec === 'ajustes' ? { fecha: aISO(hoy) } : {}) });
    return { ok: true };
  },
  async eliminar(rec, id) { BD[rec] = BD[rec].filter(x => x[PK[rec]] != id); return { ok: true }; },
  async reporte(tipo, desde, hasta) {
    const ok = f => (!desde || f >= desde) && (!hasta || f <= hasta);
    const filas = [];
    if (tipo === 'donaciones') BD.donaciones.filter(d => ok(d.fecha_recepcion)).forEach(d => d.lotes.forEach(l => {
      const p = BD.productos.find(x => x.id_producto === l.id_producto);
      filas.push({ fecha: d.fecha_recepcion, donante: BD.donantes.find(x => x.id_donante === d.id_donante)?.nombre, producto: p.nombre, cantidad: l.cantidad, unidad_medida: p.unidad_medida });
    }));
    if (tipo === 'entregas') BD.entregas.filter(e => ok(e.fecha_entrega)).forEach(e => e.detalle.forEach(x => {
      const l = BD.lotes.find(y => y.id_lote === x.id_lote);
      filas.push({ fecha: e.fecha_entrega, organizacion: BD.organizaciones.find(o => o.id_organizacion === e.id_organizacion)?.nombre, codigo_lote: l.codigo_lote, producto: l.producto, cantidad: x.cantidad });
    }));
    if (tipo === 'vencimientos') BD.lotes.filter(l => l.cantidad_disponible > 0 && ok(l.fecha_vencimiento))
      .sort((a, b) => a.fecha_vencimiento.localeCompare(b.fecha_vencimiento))
      .forEach(l => filas.push({ fecha: l.fecha_vencimiento, codigo_lote: l.codigo_lote, producto: l.producto, cantidad: l.cantidad_disponible, unidad_medida: l.unidad_medida }));
    return filas;
  }
};

/* ===== VERSIÓN CON BACKEND REAL (api.js): reemplaza todo este archivo por esto =====
async function pedir(ruta, metodo = 'GET', cuerpo) {
  const r = await fetch('/api' + ruta, { method: metodo, headers: { 'Content-Type': 'application/json' }, body: cuerpo ? JSON.stringify(cuerpo) : undefined });
  const datos = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(datos.error || 'No se pudo completar la acción.');
  return datos;
}
const API = {
  login: (correo, clave) => pedir('/login', 'POST', { correo, clave }),
  listar: rec => pedir('/' + rec),
  guardar: (rec, d, id) => id ? pedir('/' + rec + '/' + id, 'PUT', d) : pedir('/' + rec, 'POST', d),
  eliminar: (rec, id) => pedir('/' + rec + '/' + id, 'DELETE'),
  reporte: (tipo, desde, hasta) => pedir('/reportes/' + tipo + '?desde=' + desde + '&hasta=' + hasta)
};
*/
