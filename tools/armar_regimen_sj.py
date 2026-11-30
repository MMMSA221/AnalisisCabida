"""Arma data/regimen.json y data/zonas.geojson de San Juan Capital
a partir de la capa DPDU (UNIDE GeoServer, gra_DPDU_zonficacion) y la tabla de alturas 2014."""
import json, re, sys
src, outdir = sys.argv[1], sys.argv[2]
fs = [f for f in json.load(open(src))['features'] if f['properties'].get('depto') == 'Capital']

def nums(t):
    if not t: return []
    return [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:,\d+)?', t)]
# Altura según Tabla de zonificación 2014 (Res. 062-DPDU-14; Código de Edificación Folleto III 5.1.2.2)
ALT = {'R1': (28, 9), 'R2': (15, 5), 'R3': (12, 4), 'R4': (9, 3), 'R2-DUP': (None, 5), 'R3-DUP': (7, 2), 'Re2': (None, None)}
distritos, feats = {}, []
for f in fs:
    p = f['properties']; z = p['zona']; nom = p['nombre'].strip()
    key = nom if z not in ('R2-DUP', 'R3-DUP') else z + ' · ' + nom
    if key not in distritos:
        fos_c, fot_c = nums(p['fos_men_5000']), nums(p['fot_men_5000'])
        fos_g, fot_g = nums(p['fos_may_5000']), nums(p['fot_may_5000'])
        d = {'zona': z, 'nombre': nom, 'descrip': p.get('descrip'), 'normativa': (p.get('normativa') or '').replace('\n', ' · ') or None}
        if not fos_c:
            d['sin_indicadores'] = True
            d['nota'] = 'La capa de la DPDU no asigna FOS ni FOT a esta zona' + (' (' + d['normativa'] + ')' if d['normativa'] else '') + '. Los indicadores se fijan caso por caso: consultar a la DPDU.'
        else:
            d['fos'] = fos_c[-1] / 100
            d['fot'] = fot_c[-1]; d['fot_min'] = fot_c[0] if len(fot_c) > 1 else None
            if fos_g: d['fos_g'] = fos_g[-1] / 100
            if fot_g: d['fot_g'] = fot_g[-1]; d['fot_g_min'] = fot_g[0] if len(fot_g) > 1 else None
            d['frente'] = float(p['frente']); d['fondo_min'] = float(p['fondo']); d['sup_min'] = float(p['sup_min'])
            d['ret_frontal'] = p.get('ret_fronta')
            d['fondo'] = 0; d['jardin'] = 0
            h, pis = ALT.get(z, (None, None))
            if z == 'R3-DUP':
                d['fot'] = 1.2; d['fot_min'] = None  # "FOT max 1,2 altura max 7 m."
            d['h'] = h if h is not None else (pis * 3 if pis else None)
            d['pisos_max'] = pis
            d['h_por_fosfot'] = z.startswith('C')
            if z == 'R1': d['retiro45_desde'] = 18  # Folleto III 5.1.2.2: 28 m con fachada retirada desde 18 m dentro de un plano a 45°
            if z == 'R2-DUP': d['nota'] = 'Distrito Urbano Particularizado (' + d['normativa'] + '): FOT máximo 1,6 y hasta 5 pisos.'
            if z == 'R3-DUP': d['nota'] = 'Distrito Urbano Particularizado B° del Bono (' + d['normativa'] + '): FOT máximo 1,2 y altura máxima 7 m.'
        distritos[key] = d
    g = f['geometry']
    def rnd(c): return [round(c[0], 6), round(c[1], 6)] if isinstance(c[0], (int, float)) else [rnd(x) for x in c]
    feats.append({'type': 'Feature', 'properties': {'k': key}, 'geometry': {'type': g['type'], 'coordinates': rnd(g['coordinates'])}})
orden = lambda k: ({'C': 0, 'R': 1}.get(distritos[k]['zona'][0], 2), distritos[k]['zona'], k)
R = {
  'ciudad': 'sanjuan',
  'norma': 'Código de Edificación de San Juan (Res. 5580/51) · Zonificación DPDU (Res. 062-DPDU-14)',
  'fuente': {'zonificacion': 'DPDU · capa gra_DPDU_zonficacion del GeoServer UNIDE (unide.sanjuan.gob.ar), descargada 30/11/2026',
             'alturas': 'Tabla de zonificación de Capital 2014 (Res. 062-DPDU-14) y Código de Edificación, Folleto III 5.1.2.2'},
  'reglas': {
    'ciudadDefault': 'San Juan · Capital', 'absorbente': 0, 'cocheras': 'ninguna',
    'cocherasNota': 'El Código de Edificación de San Juan no exige cocheras para vivienda. Solo pide 1 cochera para discapacitados cada 25 (4%) en estacionamientos de edificios de uso público (Folleto IV, 2.1).',
    'ssComputaLabel': 'No (sin norma expresa: confirmar con DPDU)', 'maxSubsuelos': 1, 'esbeltez': 2, 'umbralGrande': 5000,
    'norma': 'CE San Juan'
  },
  'distritos': {k: distritos[k] for k in sorted(distritos, key=orden)}
}
json.dump(R, open(outdir + '/regimen.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'type': 'FeatureCollection', 'features': feats}, open(outdir + '/zonas.geojson', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(distritos), 'distritos,', len(feats), 'polígonos')
for k, d in R['distritos'].items(): print(k, '|', d.get('fos'), d.get('fot_min'), d.get('fot'), '| >5000', d.get('fos_g'), d.get('fot_g'), '| h', d.get('h'), d.get('pisos_max'), 'C' if d.get('h_por_fosfot') else '', 'SIN' if d.get('sin_indicadores') else '')
