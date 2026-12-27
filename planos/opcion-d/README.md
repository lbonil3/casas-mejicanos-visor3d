# Opción D · Edificio mixto de esquina

Alternativa a la Rev. M para el mismo lote (parcela catastral 0608U180097, Pasaje Quinta Amalia y Av. Santiago, Mejicanos).
En vez de cinco apartamentos, aprovecha la esquina con un local comercial y sube dos niveles de vivienda.

**Es un anteproyecto de distribución.** No sirve para construir ni para tramitar permisos sin levantamiento topográfico,
estudio de suelos, diseño estructural e instalaciones firmados por profesionales responsables.

## Qué propone

| Nivel | Contenido |
|---|---|
| Planta baja | Local de esquina de 58.6 m² con baño y terraza cubierta de 9.5 m² en el ochave · 4 plazas cubiertas (1 accesible), motos y bicicletas · acceso independiente de los apartamentos · 5 bodegas, cuarto de basura, cisterna y bombas · jardín de 26.3 m² en suelo permeable |
| Niveles 2 y 3 | Tres apartamentos de 2 dormitorios por nivel: A de 68.3 m², B de 62.3 m² y C de 58.4 m² (áreas libres interiores) |
| Azotea | Terraza común con pérgolas, tendederos y área técnica (tanques y calentadores solares) |

Un patio abierto de 12.45 × 3.70 m contra la colindancia norte aloja la escalera abierta y la galería de acceso de 1.20 m.

| Dato | Valor |
|---|---|
| Lote | 262.42 m² (70.11 m de perímetro) |
| Huella | 213.9 m² (81 %) |
| Área construida techada | 642 m² en tres niveles |
| Área útil de los seis apartamentos | 378.1 m² |
| Niveles | ±0.00 acceso · +3.40 · +6.46 · +9.52 azotea · +10.72 pretil |
| Escalera | 0.17 m de contrahuella y 0.29 m de huella; 20 contrahuellas en planta baja y 18 por entrepiso |

## Archivos

- `Planos_Opcion_D_Edificio_Mixto_11x17.pdf`: juego de 25 hojas en tabloide.
- `Planos_Opcion_D_Edificio_Mixto_OPAMSS_22x40.pdf`: las mismas hojas en formato 22 × 40 in, con cuadro de profesionales.
- `generador/`: el código que dibuja todo a partir de un solo modelo.

## Hojas

| Hoja | Contenido |
|---|---|
| G-00, G-01 | Portada e índice · datos, cuadro de áreas y revisión contra el reglamento de OPAMSS |
| A-01 | Conjunto, linderos con rumbos y distancias, techos |
| A-02 a A-04 | Plantas arquitectónicas amuebladas: planta baja, tipo y azotea |
| A-05, A-06 | Plantas acotadas con ejes |
| A-07 a A-09 | Apartamentos A, B y C: amueblada, acotada y cuadro de ambientes |
| A-10, A-11 | Local y terraza · estacionamiento, rampas de acera y niveles |
| A-12, A-13 | Fachadas desarrolladas y elevación del patio |
| A-14, A-15 | Cortes A–A, B–B y C–C |
| A-16 | Escalera: plantas, corte y detalle de peldaños |
| A-17, A-18 | Baños, cocinas y lavado a 1:25 |
| A-19 a A-21 | Puertas y ventanas · acabados · seguridad y evacuación |
| E-01 | Ejes y columnas (predimensionamiento, no es diseño estructural) |
| I-01 | Esquema de instalaciones y servicios |

## Cómo regenerar

```bash
cd planos/opcion-d/generador
python3 md.py                    # revisión geométrica del modelo
python3 hacer_planos.py          # los dos PDF
python3 hacer_planos.py revisar  # revisión automática de textos
python3 hacer_planos.py hoja A-07 A-12
```

Usa las primitivas de dibujo, los símbolos y las fuentes del juego Rev. M (`planos/generador`). Requiere `matplotlib` y `shapely`.

| Archivo | Qué hace |
|---|---|
| `md.py` | Modelo único: lindero desde la parcela catastral, niveles, ambientes, columnas, puertas, ventanas y muebles. Sus `checks()` verifican que nada se salga del lote ni se encime, que las plazas y las puertas queden libres de columnas, que cada ambiente habitable tenga ventana a la calle o al patio y que no haya ventanas a colindancias |
| `dd.py` | Hoja, cajetín, plantas, cotas y símbolos |
| `ds.py` | Cortes, fachadas desarrolladas y elevación del patio, generados del modelo |
| `hojas_a.py` a `hojas_d.py` | Las hojas |
| `armar.py`, `hacer_planos.py` | Orden de las hojas y generación |

La revisión de textos marca como «texto sobre una tabla» algunas etiquetas que quedan fuera del recorte de los detalles
(A-07, A-08 y A-17). Están recortadas y no se imprimen.

## Qué falta confirmar

- **Lindero.** Sale de la parcela catastral del CNR y es referencial; manda el levantamiento topográfico.
- **Pendientes de la calle.** Se estimaron en 5 % (pasaje) y 3 % (avenida). De ellas dependen los niveles del estacionamiento y del local.
- **Estacionamiento.** Hay 4 plazas y la referencia del reglamento ronda las 8. El reglamento trata esa cantidad como referencia desde febrero de 2023; hay que confirmarlo con OPAMSS en la calificación de lugar.
- **Una sola escalera.** Se apoya en que es abierta al patio; debe validarse con OPAMSS y con Bomberos.
- **Estructura.** Las columnas de 0.40 × 0.55 m están coordinadas con las tres plantas, pero son un predimensionamiento.
