/* Acceso a datos: el objeto API habla con el backend (Flask) en /api.
   Si algo falla, el backend responde {"error": "mensaje en español"}. */
async function pedir(ruta, metodo = 'GET', cuerpo) {
  let r;
  try {
    r = await fetch('/api' + ruta, {
      method: metodo,
      headers: cuerpo ? { 'Content-Type': 'application/json' } : {},
      body: cuerpo ? JSON.stringify(cuerpo) : undefined
    });
  } catch (e) { throw new Error('No hay conexión con el servidor.'); }
  const datos = await r.json().catch(() => ({}));
  if (r.status === 401 && ruta !== '/login') cerrarSesion(); // la sesión venció o el usuario fue desactivado
  if (!r.ok) throw new Error(datos.error || 'No se pudo completar la acción.');
  return datos;
}

const API = {
  login: (correo, clave) => pedir('/login', 'POST', { correo, clave }),
  logout: () => pedir('/logout', 'POST'),
  sesion: () => pedir('/sesion'),
  listar: rec => pedir('/' + rec),
  guardar: (rec, d, id) => id ? pedir('/' + rec + '/' + id, 'PUT', d) : pedir('/' + rec, 'POST', d),
  eliminar: (rec, id) => pedir('/' + rec + '/' + id, 'DELETE'),
  reporte: (tipo, desde, hasta) => pedir('/reportes/' + tipo + '?' + new URLSearchParams({ desde, hasta }))
};
