# Casas mínimas · Mejicanos — visor 3D

Visor web de las tres casas en fila del anteproyecto **versión mínima, rev. 4j** (30/11/2026). El lote, de unos **288.5 m²**, está en el pasaje Quinta Amalia y la avenida Santiago, Mejicanos, San Salvador.

Cada casa (C1, C2, C3) es independiente, con junta sísmica de 10 cm en **x = 9.00 m** y **x = 17.75 m**. Son dos plantas: planta baja a NPT ±0.00, planta alta a NPT +3.00 y azotea transitable a NPT +6.00, con pretil hasta +7.00. Hay cochera cubierta para dos vehículos, tres dormitorios y dos baños por casa. C1 y C2 tienen un estudio en planta alta que es paso a la escalera de azotea, no un dormitorio.

Es un anteproyecto para revisar el volumen, la luz y la distribución. No sustituye los planos firmados por el arquitecto o ingeniero responsable.

Sitio publicado: [https://lbonil3.github.io/casas-mejicanos-visor3d/](https://lbonil3.github.io/casas-mejicanos-visor3d/)

## Cómo verlo en local

Hace falta Node.js 22.

```bash
npm install
npm run dev
```

Abre la dirección que imprime Vite (por defecto `http://localhost:5173/casas-mejicanos-visor3d/`).

## Compilar

```bash
npm run build
```

El resultado queda en `dist/`. Para previsualizar esa carpeta:

```bash
npm run preview
```

La base de Vite es `/casas-mejicanos-visor3d/`, la misma ruta de GitHub Pages. Para servir el sitio en la raíz (Vercel, Netlify u otro host), define la variable de entorno `BASE_PATH=/` antes de `npm run build`.

## Publicar

### GitHub Pages

El repositorio incluye `.github/workflows/pages.yml`. En cada push a `main` el workflow ejecuta `npm ci` y `npm run build`, sube `dist/` con `actions/upload-pages-artifact` y lo publica con `actions/deploy-pages`.

En el repositorio, Pages debe usar **GitHub Actions** como origen (`build_type=workflow`). La URL es `https://lbonil3.github.io/casas-mejicanos-visor3d/`.

### Vercel o Netlify

También se puede publicar el sitio estático en Vercel o Netlify:

1. Comando de build: `npm run build`
2. Directorio de salida: `dist`
3. Variable de entorno: `BASE_PATH=/`

Sin esa variable, los assets buscan el prefijo `/casas-mejicanos-visor3d/` y no cargan en la raíz del dominio.

## Opción edificio de apartamentos: realidad aumentada

Además del visor de las tres casas, el sitio publica la alternativa de **edificio de apartamentos** (PB de parqueo + 2 niveles y azotea transitable; 5 apartamentos desde la Rev. L; lote catastral desde la Rev. M).

**Rev. B (01/12/2026):** rediseño con escalera común abierta en el jardín (tramos de 1.25 m, Art. VI.17/VI.18 de OPAMSS), columnas fuera de las ventanas, 4 estacionamientos de 3.30–3.70 m libres más motos, y modelo 3D/AR generado del mismo modelo que el juego de 50 planos 11×17:

- **Realidad aumentada:** [https://lbonil3.github.io/casas-mejicanos-visor3d/ar/](https://lbonil3.github.io/casas-mejicanos-visor3d/ar/). En iPhone/iPad (Safari) abre AR Quick Look con tres versiones USDZ: maqueta 1:50, maqueta abierta 1:50 (sin techo ni nivel 2), construcción en tiempo real 1:50 (~96 s en bucle, pieza por pieza: excavación, zapatas, armaduras, columnas, paredes, losas con puntales y viguetas, escalera, techo, cerramientos y acabados, con camión de concreto, andamios y obreros) y tamaño real 1:1. En Android usa `<model-viewer>` con Scene Viewer / WebXR.
- **Modelo 3D navegable:** [https://lbonil3.github.io/casas-mejicanos-visor3d/apartamentos/](https://lbonil3.github.io/casas-mejicanos-visor3d/apartamentos/) (página autocontenida, con recorrido a pie). Abre en **estilo dibujo** (sombreado por bandas con sombras de color, brillo duro en metal y vidrio, luz de borde, contornos de tinta y cielo en degradado); el botón «Estilo» del menú vuelve al estilo realista. Las personas (mujer, hombre y niño), los autos (sedán y camioneta) y las motos son modelos de dibujo de diseño propio, sin marcas.

**Rev. K (02/12/2026):** mobiliario y artefactos detallados (camas, sofás, comedores, cocinas con puertas y salpicadero, baños con mueble y espejo), personas de escala, autos detallados, motos y bicicletas, azotea amueblada (comedor y sala bajo las pérgolas, parrilla, camastros, jardineras y guirnaldas de luz), jardín con bancas, lajas, arbustos y bolardos, y contexto de calle en el AR (acera, cordón, calles y autos estacionados).

**Rev. L (04/12/2026):** planta baja con un quinto apartamento (apto. C, 1 dormitorio y 39 m², con entrada propia por el pasaje y patio con seto) y 5 estacionamientos (uno compacto, con 2 motos y 3 bicicletas colgadas); 5 bodegas, cuarto de basura y cuarto de bombas en el ala poniente, cisterna bajo el jardín poniente y centro de medición de 6 medidores en la fachada oriente; baños del apto. A más anchos. El visor suma el recorrido «Apto. C (PB)» y corrige las hojas de las puertas de planta baja, que quedaban 0.53 m sobre el piso.

**Rev. M (13/12/2026):** el lote pasa a ser la parcela catastral 0608U180097 del CNR (262.6 m², 9 % menor que el lote del anteproyecto; lindero referencial, a confirmar con topografía). El edificio conserva su tamaño y pierde los retiros: muro norte en colindancia, fachada sur en el lindero en sus extremos, cara poniente quebrada y ochave mayor en la esquina, por donde ahora entra el apto. C. El centro de medición pasa a la fachada oriente y el colector de aguas negras corre bajo el piso del estacionamiento.

Los archivos están en `public/ar/` y `public/apartamentos/`; Vite los copia tal cual a `dist/`, así que no cambian el build del visor de las casas.

## Opción D: edificio mixto de esquina

Otra alternativa para el mismo lote: local comercial de esquina y estacionamiento en planta baja, y seis apartamentos
de dos dormitorios en dos niveles. El juego de 25 hojas y su generador están en [`planos/opcion-d`](planos/opcion-d).
Es un anteproyecto; todavía no está en el visor 3D.

## Qué se puede hacer en el visor

- Orbitar, hacer zoom y desplazar, con botones en pantalla (acercar, alejar, girar, flechas) y vistas frente, atrás, izquierda, derecha, arriba e isométrica.
- Recorrer la casa a 1.60 m de altura de ojos (WASD y ratón; en el teléfono, joystick y arrastre). El piso sigue la losa y los peldaños.
- Encender o apagar cada casa y cada planta (baja, alta, azotea).
- Ocultar las losas para ver el interior, o cortar el modelo de norte a sur y en altura.
- Leer el nombre y el área de los ambientes que traen rótulo en el plano. Los rótulos que quedan detrás de un muro o se pisan en pantalla se ocultan; si compiten, gana el nombre del ambiente. Caseta, tanque y tragaluz solo aparecen en la vista Azotea o al pasar el cursor.
- Ver el contorno del lote, la calle al sur, la avenida Santiago al oriente y la flecha del norte (el +Y del plano).
- Mover la hora y el mes del sol (latitud 13.7° N) para mirar la luz natural.
- Medir una distancia con dos clics.

## De dónde sale el modelo

El DXF `dxf/Planos_Casas_Minimas_rev4j.dxf` es la exportación CAD del juego de planos. No es un sólido 3D: son plantas, losas y vanos en 2D, repetidos en varias láminas. El visor no lo lee en el navegador. Un script lo convierte a JSON y otro arma el glTF.

```bash
pip install -r scripts/requirements.txt   # ezdxf y shapely
npm run textures   # opcional: vuelve a bajar las texturas CC0
npm run model      # extract + gltf → data/model.json y public/models/casas.glb
```

1. `scripts/extract_dxf.py` toma la planta baja en el origen, la planta alta desplazada (+40 m, 0) y la azotea / pretiles (+80 m, +40 m). Las losas salen de la capa `E-LOSA` (desplazadas −30 m en Y). Escribe `data/model.json` y `public/model/meta.json` (ambientes, lote, notas).
2. `scripts/build-gltf.mjs` extruye muros y losas, abre puertas y ventanas, arma escaleras, pretiles, celosía, casetas y tanques, y exporta `public/models/casas.glb` con texturas embebidas. Los nodos se llaman `C1`, `C1_PB`, `C1_PA`, `C1_AZ` (igual C2 y C3) para que el visor pueda ocultarlos. El visor lo carga con `GLTFLoader`.

Las texturas viven en `textures/` (ver [CREDITS.md](CREDITS.md)). El glTF ya generado está en el repositorio: `npm run build` no necesita Python ni volver a descargar nada.

## Materiales

PBR (`MeshStandardMaterial` / vidrio con transmisión física):

- bloque de concreto en las medianeras de la junta
- repello exterior en fachadas y pretiles, repello interior en tabiques
- concreto expuesto en losas, columnas y base del tanque
- cerámica en pisos habitables y concreto alisado en la cochera
- membrana (concreto pintado) en la azotea transitable
- teja de barro solo en la cubierta a dos aguas de la caseta
- madera en puertas y marcos, metal en celosía, barandales y portón
- vidrio con transmisión en ventanas y tragaluces

El repetido de cada textura sigue el tamaño real de la muestra (1 m, 1.5 m, 2 m, etc.).

Los muros salen de las polilíneas cerradas de `A-MUROS` y `A-MUROS-MED`. Donde el vano es un hueco entre esas polilíneas (no un recorte de altura), el extractor repone el muro y el glTF abre solo la puerta o la ventana, dejando dintel. También completa la fachada que falta en el borde de la losa (el portón sur de la cochera queda abierto), la junta sísmica con un muro de 15 cm a cada lado, el cerramiento de la escalera y el pretil de 1.00 m. La celosía norte sigue hasta 1.80 m. `npm run build` compara la longitud conservada con el DXF y termina con error si falta muro o queda fachada sin cerrar.

## Qué está aproximado

El panel del visor lista el detalle. En resumen:

- El espesor de losa se tomó en 15 cm. Los cielos falsos (C-1 a N+2.75, C-2/C-3 a N+5.55) no se modelan.
- La altura de puertas (2.10 m) y la de casi todas las ventanas no vienen acotadas. La excepción es la ventana sur del estudio de C1 y C2: 1.20 × 1.50 m.
- La cochera usa los rótulos 1.85 × 4.70 alrededor del texto; el área del cuadro es mayor porque incluye circulación. El portón es esquemático.
- La celosía de 1.80 m va en los bordes de losa que miran al norte. El DXF no conservó el código de color del plano (pretil verde de 1.00 m / celosía roja de 1.80 m).
- La caseta sigue el ojo de escalera más 15 cm de muro. Su cubierta a dos aguas es una interpretación: el rótulo marca un nivel N+8.20 [VAR], no un faldón. Por eso la teja solo aparece ahí.
- Tragaluces y cuerpo del tanque de 750 L están ubicados con el rótulo. La base 1.20 × 0.90 × 0.12 y la columna 20 × 20 hasta N+7.08 sí salen del plano.
- La pendiente del 1.5 % de la azotea hacia la calle no está modelada: la losa es horizontal a N+6.00.
- La posición del sol usa una ecuación simplificada para 13.7° N, no un archivo climático.
- El repello interior o exterior se asigna por muro (perímetro, tabique o medianera), no cara por cara.

## Datos que sí vienen del plano

- Lote 288.52 m² (el contorno del DXF da 288.51 m²). Huella y áreas de ambiente según los rótulos de la planta.
- NPT: planta baja 0.00, cochera −0.05, patio-pozo −0.10, planta alta +3.00, azotea +6.00, pretil +7.00.
- Escalera de 17 contrapasos de 17.65 cm y 1.00 m de ancho. En C1 y C2 se sube hacia el norte; en C3, hacia el sur.
- Muro ciego en el lindero poniente, sin vanos.
