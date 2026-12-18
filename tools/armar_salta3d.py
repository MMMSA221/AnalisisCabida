#!/usr/bin/env python3
"""Copia de Salta3D (Municipalidad de Salta) para la herramienta de cabida.

Descarga de la API de Salta3D el régimen urbanístico por distrito (CPUA II, Ord. 16.486),
los usos permitidos por distrito (Anexo 3.2) y las zonas de Transferencia de Potencial
Constructivo (Dec. 413/26), y los guarda en un solo archivo compacto: data/salta3d.json.

La app usa este archivo como respaldo cuando el proxy de Salta3D no está disponible
(la API de Salta3D solo acepta pedidos desde su propio sitio).

Uso:  python3 tools/armar_salta3d.py [carpeta_salida]      (por defecto: data)
"""
import json
import sys
import time
import urllib.parse
import urllib.request

API = 'https://geocloud.municipalidadsalta.gob.ar/salta3d/api/v1'
NUM = ('frente_min', 'sup_minima', 'fos', 'fot_privado', 'fot_pub_creado', 'fot_pub_tdp', 'r_jardin',
       'r_fondo_coef', 'r_basamento', 'r_frente', 'r_lateral', 'h_fot_priv', 'h_fot_pub', 'h_fot_basamento', 'h_max')
TXT = ('tipo_distrito', 'descripcion', 'especificidad', 'modalidad', 'fot_pub_emi_rec', 'observaciones')
ESTADO = {'Permitido': 'P', 'Condicionado': 'C', 'Prohibido': 'X'}


def get(path):
    for intento in range(3):
        try:
            req = urllib.request.Request(API + path, headers={'User-Agent': 'ECIPSA-AnalisisCabida/1.0'})
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.load(r)
            if not d.get('success'):
                raise RuntimeError('respuesta sin success: ' + path)
            return d
        except Exception as e:  # noqa: BLE001
            if intento == 2:
                raise
            print('  reintento', path, e, file=sys.stderr)
            time.sleep(2)


def num(v):
    if v in (None, ''):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'data'
    reg = get('/regimen')['data']
    regimen = []
    for r in reg:
        x = {'distrito': r['distrito'].strip()}
        for k in NUM:
            x[k] = num(r.get(k))
        for k in TXT:
            v = r.get(k)
            x[k] = v.strip() if isinstance(v, str) and v.strip() else None
        regimen.append(x)
    print(len(regimen), 'filas de régimen')

    # Usos: catálogo único de actividades y, por distrito, una cadena con el estado de cada una (P/C/X/-)
    cat, idx, usos = [], {}, {}
    for d in sorted({r['distrito'] for r in regimen}):
        try:
            u = get('/actividades/distrito/' + urllib.parse.quote(d))['data']
        except Exception as e:  # noqa: BLE001
            print('  sin usos para', d, e, file=sys.stderr)
            continue
        est = {}
        for grupo, items in (u.get('categorias') or {}).items():
            for a in items:
                key = (grupo, a.get('subcategoria') or '', a.get('actividad') or '')
                if key not in idx:
                    idx[key] = len(cat)
                    cat.append(list(key))
                est[idx[key]] = ESTADO.get(a.get('estado'), '?')
        if est:
            usos[d] = est
        time.sleep(0.15)
    usos_txt = {d: ''.join(e.get(i, '-') for i in range(len(cat))) for d, e in usos.items()}
    print(len(usos_txt), 'distritos con usos ·', len(cat), 'actividades')

    tz = get('/tpc/zonas')['data']
    keep = ('zona', 'distrito', 'valor_suelo_min', 'valor_suelo_max', 'fot_privado', 'incidencia_min', 'incidencia_max', 'incidencia', 'es_zona_receptora', 'nota')
    tpc = [{k: (num(z.get(k)) if k not in ('distrito', 'es_zona_receptora', 'nota') else z.get(k)) for k in keep}
           for z in (tz.get('emisores') or []) + (tz.get('receptores') or [])]
    print(len(tpc), 'zonas TPC')

    res = {
        'fuente': 'Salta3D · Municipalidad de la Ciudad de Salta (DGSIG / IDEMSa) · ' + API,
        'copia': time.strftime('%Y-%m-%d'),
        'regimen': regimen,
        'actividades': cat,
        'usos': usos_txt,
        'tpc': tpc,
    }
    path = out.rstrip('/') + '/salta3d.json'
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, separators=(',', ':'))
    print('listo:', path)


if __name__ == '__main__':
    main()
