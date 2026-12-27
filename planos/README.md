# Planos del edificio de 5 apartamentos — Rev. M

Fuentes del juego de planos (anteproyecto) del edificio de apartamentos en Mejicanos, San Salvador, y los archivos que se generan con ellas.

> **Anteproyecto.** No apto para construcción sin revisión, cálculo y firma de arquitecto e ingenieros responsables, ni sin aprobación de OPAMSS.

## Lote (Rev. M)

Desde la Rev. M el lote es la **parcela catastral 0608U180097** del CNR (sector U18 de Mejicanos, 262.6 m²), tomada de la capa de planimetría del [geovisor de OPAMSS](https://geovisor.opamss.org.sv/server/rest/services/Geo_OPAMSS_Planimetria/MapServer) (capa 8) y llevada a las coordenadas del modelo en `generador/m.py`. Es un lindero referencial, 9 % menor que el lote del anteproyecto (288.5 m²): hay que confirmarlo con la ubicación catastral del CNR y un levantamiento topográfico. El edificio conserva su tamaño y pierde los retiros: muro norte en colindancia, fachada sur en el lindero en sus extremos y ochave mayor en la esquina.

## Qué hay aquí

| Archivo | Qué es |
|---|---|
| `Planos_Edificio_5_Apartamentos_RevM_11x17.pdf` | Juego completo, 125 hojas en tabloide (11 × 17 in) |
| `Planos_Edificio_5_Apartamentos_RevM_OPAMSS_22x40.pdf` | El mismo juego en formato OPAMSS (22 × 40 in) |
| `Presupuesto_Apartamentos_Mejicanos_RevM.xlsx` | Excel de costos: resumen, supuestos, presupuesto por partida y planilla de acero |
| `generador/` | Scripts de Python que dibujan los planos y arman el Excel |

**No hay DXF de los apartamentos.** Estos planos se dibujan directo a PDF con matplotlib; nunca pasaron por CAD. El único DXF del repositorio es el de las casas mínimas (`dxf/Planos_Casas_Minimas_rev4j.dxf`), que es un proyecto anterior.

## Cómo regenerar

Requisitos:

- Python 3.11 o más nuevo (se generó con 3.13).
- Los paquetes de `generador/requirements.txt`.
- LibreOffice (`soffice` en el PATH), solo para recalcular el Excel.

```bash
cd planos/generador
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Los tres pasos, en este orden:

```bash
python3 presu2.py          # 1. escribe el Excel de costos (con fórmulas, sin valores)
python3 recalcular.py      # 2. LibreOffice calcula las fórmulas y las guarda en el Excel
python3 hacer_planos.py    # 3. genera los dos PDF (unos 3 a 4 minutos)
```

El orden importa: las hojas F-02 a F-06 (cantidades, flujo de caja, colados) leen los valores del Excel. Si se salta el paso 2, el paso 3 falla con `KeyError`. Abrir el Excel en Excel o LibreOffice y guardarlo hace lo mismo que `recalcular.py`.

Si solo cambió un dibujo y no el presupuesto, basta el paso 3.

Otras formas de usar `hacer_planos.py`:

```bash
python3 hacer_planos.py tabloide         # solo el PDF 11x17
python3 hacer_planos.py opamss           # solo el PDF 22x40
python3 hacer_planos.py hoja A-17 F-12   # solo esas hojas, a generador/out.pdf (para probar un cambio)
python3 hacer_planos.py revisar          # revisión automática: textos fuera del marco, encimados o que no caben
```

`revisar` debe terminar con `hojas con observaciones: {}` en los dos formatos antes de entregar un juego.

## Cómo está organizado el generador

| Archivos | Contenido |
|---|---|
| `m.py` | **El modelo del edificio**: lote, ejes, columnas, muros, puertas, ventanas, niveles. Casi todo cambio de diseño empieza aquí |
| `dr.py` | Primitivas de dibujo, formato de hoja, cajetín y la revisión automática |
| `build.py` | Lista de hojas en orden (`REG`) y armado del PDF |
| `plans.py`, `elev.py`, `mep.py`, `ent.py`, `fig2d.py`, `furn2.py` | Plantas, fachadas, instalaciones, entorno, figuras y mobiliario |
| `sg.py`, `sz.py`, `sp.py`, `sx.py` | Generales: portada, índice, separadores, perspectivas |
| `sa.py`, `sa10.py`, `sb.py`, `sc.py`, `sd.py`, `sk.py`, `sn.py`, `sq.py` | Arquitectura (hojas A y T) |
| `se.py`, `sv.py`, `sm.py`, `sm2.py` | Estructura (hojas E), incluidas las memorias de cálculo |
| `sh.py`, `sh10.py`, `shi.py` | Hidráulica (hojas H) |
| `sel.py`, `sel9.py`, `sel10.py` | Electricidad (hojas EL) |
| `sf.py` a `sf7.py` | Obra: logística, secuencia, cronograma, y el manual de construcción (F-07 a F-22) |
| `presu2.py`, `recalcular.py` | Excel de costos |
| `shrink.py` | Recomprime las imágenes del PDF final |
| `exp3d.py`, `furn3d.py` | Exportan el modelo a JSON para el visor 3D (escribe en la carpeta temporal del sistema) |
| `rutas.py` | Rutas relativas; no hay rutas fijas a ninguna máquina |
| `estructura/` | Modelo estructural en OpenSees y sus resultados |
| `fonts/` | Barlow Semi Condensed (licencia SIL Open Font) |

### Lo que el generador no rehace

- **Imágenes** (`cover.png`, `persp_*_r.jpg`, `sep_*.jpg`): son renders de Blender que se hicieron aparte. Los planos solo las insertan.
- **Resultados estructurales** (`estructura/res_rect40x55_b7.pkl`, `rev_rect40x55_b7.pkl`): las hojas E-16 a E-24 los leen ya calculados. Para rehacerlos tras cambiar la estructura:

  ```bash
  cd estructura
  python3 analisis.py rect40x55_b7    # corre el modelo en OpenSees
  python3 revision.py rect40x55_b7    # revisa derivas, columnas, vigas, nudos y zapatas
  ```

  Estos dos comandos no se volvieron a correr desde esta carpeta; se probó solo la lectura de los resultados guardados.

## Comprobado

El 5 de diciembre de 2026 se regeneró todo desde esta carpeta, con los tres pasos de arriba. Los dos PDF salieron con 125 hojas y el mismo texto que los entregados, el Excel con el mismo total (US$ 627,996) y la revisión automática limpia en los dos formatos.

## Opción D

La alternativa de edificio mixto de esquina (local, estacionamiento y seis apartamentos) tiene su propio juego de planos y generador en [`opcion-d`](opcion-d).
