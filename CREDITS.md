# Créditos y licencias

Las texturas de este visor son de [Poly Haven](https://polyhaven.com) y se publican bajo **CC0** (dominio público). Se descargaron en 1K JPG (albedo, normal OpenGL, roughness y oclusión ambiental cuando existe) y se recomprimieron para el repositorio. El tamaño de baldosa es el que publica Poly Haven y se usa para el repetido en metros reales.

| Uso en el modelo | Asset | Autor | Baldosa |
| --- | --- | --- | --- |
| Bloque de concreto (medianeras) | [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 2.00 m |
| Repello exterior | [White Stucco 02](https://polyhaven.com/a/white_stucco_02) | Dimitrios Savva | 1.80 m |
| Repello interior | [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 1.00 m |
| Concreto expuesto (losas, columnas, base de tanque) | [Concrete Floor 02](https://polyhaven.com/a/concrete_floor_02) | Rob Tuytel | 2.00 m |
| Piso de cochera | [Smooth Concrete Floor](https://polyhaven.com/a/smooth_concrete_floor) | Dimitrios Savva | 2.00 m |
| Piso cerámico | [Floor Tiles 08](https://polyhaven.com/a/floor_tiles_08) | Rob Tuytel | 1.50 m |
| Azotea transitable (aproximación del impermeabilizante) | [Concrete Floor Painted](https://polyhaven.com/a/concrete_floor_painted) | Rob Tuytel | 2.00 m |
| Teja, solo en la cubierta inclinada de la caseta | [Clay Roof Tiles](https://polyhaven.com/a/clay_roof_tiles) | Amal Kumar | 4.00 m |
| Puertas y marcos | [Fine Grained Wood](https://polyhaven.com/a/fine_grained_wood) | Rob Tuytel | 0.60 m |
| Celosía, barandales y portón | [Metal Plate](https://polyhaven.com/a/metal_plate) | Rob Tuytel | 0.50 m |

El vidrio no usa textura: es un material con transmisión física (`KHR_materials_transmission`, `KHR_materials_volume`, `KHR_materials_ior`).

El terreno, la calle y la acera son colores planos, no fotografías.

### Edificio de 4 apartamentos (`public/ar/` y `public/apartamentos/`)

Usa las texturas anteriores (repello exterior e interior, concreto alisado, cerámica en baños y escalera, madera) y estas otras de Poly Haven, también **CC0**, en 1K JPG recomprimidas:

| Uso en el modelo | Asset | Baldosa |
| --- | --- | --- |
| Enchape de ladrillo del núcleo de escalera | [Large Red Bricks](https://polyhaven.com/a/large_red_bricks) | 2.00 m |
| Grama del jardín común | [Leafy Grass](https://polyhaven.com/a/leafy_grass) | 2.00 m |
| Techo de lámina | [Corrugated Iron](https://polyhaven.com/a/corrugated_iron) | 1.12 m |
| Adoquín de senderos | [Concrete Pavers](https://polyhaven.com/a/concrete_pavers) | 1.92 m |
| Porcelanato de apartamentos | [Marble 01](https://polyhaven.com/a/marble_01) | 1.50 m |

En el repello y el concreto alisado se aclaró el tono del albedo para acercarlo a la pintura clara del proyecto.

Three.js se usa bajo la licencia MIT. El modelo geométrico sale del DXF del anteproyecto (rev. 4j), incluido en `dxf/`.
