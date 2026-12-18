# Bitácora · Análisis de Cabida

Autor: Manuel Sagarraga (Planificación de Producción) · Último cambio: 18/12/2026 · Confidencialidad: No (a confirmar)

Qué es: herramienta web de normativa urbana y cabida máxima por lote para Córdoba capital, Salta capital y San Juan capital, con cartera compartida de lotes. Se publica en GitHub Pages desde este repositorio y se entra por el hall de herramientas. La bitácora de San Juan está en `sanjuan/BITACORA.md` del proyecto «Analisis Cabida».

Cómo se usa: se elige la ciudad, se busca o se toca el lote en el mapa y la ficha muestra lote, normativa y cabida. Para actualizar los datos copiados de Salta: `python3 tools/armar_salta3d.py data`. Es una app interactiva: no lleva `EJECUCIONES.csv` (ver Puntos a revisar).

Beneficio: antes [a estimar] h/mes · ahora [a estimar] h/mes · Nueva capacidad: en Salta, la ficha municipal completa de la parcela (PRAC, afectaciones, valores del suelo, usos, TPC) y la comparación de dos lotes en un minuto.

| Fecha | Cambio |
|---|---|
| 18/12/2026 | **Salta3D en Salta capital.** El régimen de los 62 distritos (antes 15), con modalidades de los DSA (parcela individual, CUM, CLE), sale de Salta3D. Si la ficha del Anexo 4.2 dice otra cosa, la ficha lo avisa con las dos fuentes (CC4: altura 18 m Salta3D / 19 m ficha; AC4: FOS 70 % Salta3D / 55 % ficha). Con el proxy desplegado: distrito exacto de la parcela (sectores SL y convenios), polígono, PRAC con ficha y altura, afectación vial, electroducto, valores del suelo, zona TPC, obras, PH y búsqueda por catastro, SMP o calle. Sin proxy: copia `data/salta3d.json`. |
| 18/12/2026 | **Capas de IDEMSa corregidas.** La Municipalidad renombró las capas: la de distritos (`Zonificacion_CPUA2025_CGO_15102025`) ya no existía y la detección del distrito en Salta estaba caída. Ahora: `cpua_zonificacion_20251015`, `cpua_prac_2022`, `cpua_piu` y `cpua_puc_2025` (perímetro urbano consolidado, en lugar de la clasificación del suelo anterior al CPUA 2025). |
| 18/12/2026 | **Usos permitidos y simulador TPC (Salta).** Cuadro de usos por distrito (Anexo 3.2) con filtros, y simulador de Transferencia de Potencial Constructivo (Dec. 413/26) con la fórmula de Salta3D: FEE, m² que gana el receptor, valor oficial y banda 80–120 %, saldo del emisor y tope del receptor. |
| 18/12/2026 | **Comparador A/B en las tres ciudades.** Lote A fijo contra el lote actual, también entre ciudades, con diferencias y porcentajes; se imprime solo. |
| 18/12/2026 | **Visor nuevo.** Estructura tipo Salta3D con la identidad ECIPSA: mapa a pantalla completa, buscador y ficha flotantes en paneles de vidrio (se puede ocultar la ficha), tema oscuro opcional (mapa base oscuro), cifras en JetBrains Mono, portada de ciudades nueva. En celular se mantiene el mapa arriba y la ficha abajo. |
| 18/12/2026 | **Modo claro por defecto**, con una paleta más suave (fondo gris claro, paneles blancos, sombras livianas, cifras en Urbanist). El oscuro queda en el botón de tema. |
| 18/12/2026 | `supabase/functions/salta3d`: proxy de solo lectura (la API de Salta3D solo responde a su propio sitio). Probado contra la API real: rutas, parámetros, orígenes, 404 de parcela y caché. Verificado en navegador: Salta con y sin proxy, Córdoba, San Juan, comparador, tema claro y celular. |

Puntos a revisar:
- **Desplegar el proxy** en el Supabase de Herramientas (Tecnología): `supabase functions deploy salta3d --no-verify-jwt`. Hasta entonces Salta usa la copia y no trae la ficha municipal de la parcela.
- **Permiso de la Municipalidad:** la API de Salta3D es interna (no es un servicio publicado). Conviene avisar o pedir acceso a la Dirección General de SIG; puede cambiar sin aviso.
- **CC4 y AC4:** Salta3D y la ficha del Anexo 4.2 difieren. Se usa Salta3D por decisión del 18/12/2026; confirmar con la Coordinación de Planificación Territorial.
- **DSA, parcela individual:** Salta3D publica FOS 3 % con FOT 1,5 (DSA AN2: FOT 0,1). Parecen errores de carga; verificar en el Anexo 4.3 antes de usar esas cifras.
- **Superficie:** Salta3D trae superficie de terreno 0 en algunas parcelas (p. ej. España 650): la herramienta usa la de IDESA o la del polígono.
- La cabida no descuenta retiros laterales ni el retiro de la torre sobre el basamento (se avisa en la ficha).
- `EJECUCIONES.csv`: definir con Tecnología si se registra cada análisis aparte de la cartera.
- Horas a estimar.
- Ubicación definitiva: falta la ruta de la carpeta «Creaciones con IA – [Área]».

Registrado en «[Excel de control del área]»: pendiente.
