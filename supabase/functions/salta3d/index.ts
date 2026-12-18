// Proxy de solo lectura hacia la API de Salta3D (Municipalidad de la Ciudad de Salta).
//
// Por qué: la API de Salta3D solo responde al navegador cuando el pedido sale de su propio sitio
// (Access-Control-Allow-Origin fijo). Esta función hace el pedido desde el servidor y lo devuelve
// con CORS para la herramienta de Análisis de Cabida.
//
// Seguridad: solo GET, solo las rutas y parámetros de la lista, solo los orígenes permitidos.
// No guarda nada ni usa claves: la API de Salta3D es de consulta pública.
//
// Despliegue (Tecnología):
//   supabase functions deploy salta3d --no-verify-jwt --project-ref <ref del Supabase de Herramientas>
//   Opcional: supabase secrets set SALTA3D_ORIGENES="https://mmmsa221.github.io,https://otro.dominio"
// Prueba:
//   curl "https://<ref>.supabase.co/functions/v1/salta3d/parcelas/coordenadas?lng=-65.4117&lat=-24.7883" -H "Origin: https://mmmsa221.github.io"

const API = 'https://geocloud.municipalidadsalta.gob.ar/salta3d/api/v1';

const ORIGENES_BASE = ['https://mmmsa221.github.io', 'http://localhost:8000', 'http://127.0.0.1:8000'];

// Ruta → segundos de caché en el navegador
const RUTAS: Array<[RegExp, number]> = [
  [/^\/parcelas\/coordenadas$/, 600],
  [/^\/parcelas\/buscar$/, 600],
  [/^\/parcelas\/gid\/\d{1,9}$/, 600],
  [/^\/parcelas\/\d{1,9}$/, 600],
  [/^\/parcelas\/\d{1,9}\/(obras|ph)$/, 600],
  [/^\/regimen$/, 86400],
  [/^\/regimen\/[A-Za-z0-9 %\-]{1,40}$/, 86400],
  [/^\/actividades\/categorias$/, 86400],
  [/^\/actividades\/distrito\/[A-Za-z0-9 %\-]{1,40}$/, 86400],
  [/^\/tpc\/zonas$/, 86400],
];

// Parámetros admitidos (el resto se descarta)
const PARAMS: Record<string, RegExp> = {
  lng: /^-?\d{1,3}(\.\d{1,12})?$/,
  lat: /^-?\d{1,3}(\.\d{1,12})?$/,
  q: /^.{1,80}$/s,
  limite: /^\d{1,2}$/,
};

function origenes(): string[] {
  let extra = '';
  try {
    // deno-lint-ignore no-explicit-any
    extra = (globalThis as any).Deno?.env?.get('SALTA3D_ORIGENES') || '';
  } catch (_e) { /* sin permiso de env: solo los de base */ }
  return ORIGENES_BASE.concat(extra.split(',').map((s) => s.trim()).filter(Boolean));
}

function cors(origin: string | null): Record<string, string> {
  const ok = origin && origenes().includes(origin);
  return {
    'Access-Control-Allow-Origin': ok ? origin! : ORIGENES_BASE[0],
    'Access-Control-Allow-Methods': 'GET, OPTIONS',
    'Access-Control-Allow-Headers': 'content-type',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
  };
}

function json(body: unknown, status: number, headers: Record<string, string>): Response {
  return new Response(JSON.stringify(body), { status, headers: { ...headers, 'Content-Type': 'application/json; charset=utf-8' } });
}

export async function handler(req: Request): Promise<Response> {
  const origin = req.headers.get('Origin');
  const h = cors(origin);
  if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: h });
  if (req.method !== 'GET') return json({ success: false, error: { message: 'Solo lectura (GET)', code: 'METHOD' } }, 405, h);
  if (origin && !origenes().includes(origin)) return json({ success: false, error: { message: 'Origen no permitido', code: 'ORIGIN' } }, 403, h);

  const url = new URL(req.url);
  // La ruta llega como /salta3d/<ruta> (o /functions/v1/salta3d/<ruta>): se toma lo que sigue a "salta3d"
  const i = url.pathname.indexOf('/salta3d');
  const ruta = i >= 0 ? url.pathname.slice(i + '/salta3d'.length) || '/' : url.pathname;
  const regla = RUTAS.find(([re]) => re.test(ruta));
  if (!regla) return json({ success: false, error: { message: 'Ruta no admitida: ' + ruta, code: 'ROUTE' } }, 400, h);

  const qs = new URLSearchParams();
  for (const [k, v] of url.searchParams) if (PARAMS[k] && PARAMS[k].test(v)) qs.set(k, v);
  const destino = API + ruta + (qs.toString() ? '?' + qs.toString() : '');

  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), 15000);
  try {
    const r = await fetch(destino, { signal: ctl.signal, headers: { Accept: 'application/json', 'User-Agent': 'ECIPSA-AnalisisCabida/1.0 (proxy)' } });
    const txt = await r.text();
    // Se reenvía el JSON tal cual (también los 404 de "parcela no encontrada", que traen success:false)
    const esJson = /^\s*[\[{]/.test(txt);
    if (!esJson) return json({ success: false, error: { message: 'Salta3D respondió sin JSON (HTTP ' + r.status + ')', code: 'UPSTREAM' } }, 502, h);
    return new Response(txt, {
      status: r.status,
      headers: { ...h, 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': r.ok ? 'public, max-age=' + regla[1] : 'no-store' },
    });
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    return json({ success: false, error: { message: 'Salta3D no respondió: ' + msg, code: 'UPSTREAM' } }, 504, h);
  } finally {
    clearTimeout(t);
  }
}

// deno-lint-ignore no-explicit-any
const D = (globalThis as any).Deno;
if (D && typeof D.serve === 'function') D.serve(handler);
