# Gabinete del controlador de la bomba de aguas grises

Caja imprimible en 3D, base + tapa, para la fuente AC-DC 220 V → 5 V, el ESP32 DevKitC V4 (WROOM-32U) y el módulo relé de 1 canal.
Estado (2026-12-03): **diseñado y verificado en CAD, sin imprimir ni probar con las placas reales.**
Las medidas de las placas salen de la foto IMG_7853 sobre grilla de 1 cm (±0,5 mm): fuente 29,5 × 18,5 mm de PCB, relé 34 × 26,5 mm con agujeros a 29,7 × 21,5 mm entre centros, DevKitC 55,5 × 28,5 mm con el módulo sobresaliendo 5,8 mm. La altura de la fuente (18 mm) no se ve en la foto: medila con calibre antes de imprimir.

![Con las placas](render_con_placas.png)

## Archivos
| Archivo | Uso |
|---|---|
| `gabinete.py` | Fuente paramétrica (CadQuery). Cambiar medidas arriba de todo y correr `~/.venvs/cad/bin/python gabinete.py` |
| `gabinete_ensamble.step` | Base + tapa juntas, para abrir en Fusion 360 |
| `gabinete_base.step`, `gabinete_tapa.step` | Cada pieza suelta |
| `gabinete_base.stl`, `gabinete_tapa.stl` | Para el slicer (la tapa ya viene dada vuelta) |

En Fusion: *File → Open* (o *Upload*) el `.step`. Queda como cuerpo sólido editable con *Direct Edit*; para cambiar
medidas de fondo conviene tocar los parámetros del `.py` y volver a exportar.

## Diseño
- Exterior 121 × 71 × 43,5 mm (141 mm con las orejas de fijación a la pared, tornillo de 4 mm).
- **Dos compartimientos separados por un tabique de pared a tapa:** izquierda 220 V (fuente + relé), derecha baja tensión (ESP32).
  Solo cruzan el tabique, por dos ventanas, los Dupont de VCC/GND/IN del relé (los pines del relé salen horizontales y quedan apuntando a esa ventana) y el 5 V/GND de la fuente.
- Relé sobre 4 torres M3 con la bornera NO/COM/NC mirando a la pared de los prensaestopas, a 17 mm para poder ajustar los cables.
- Fuente sin agujeros: va entre topes, con los terminales planos hacia la pared de atrás (8 mm libres para soldar los cables). Fijarla con una gota de silicona.
- ESP32 a 25 mm del piso sobre dos pilares entre las filas de pines (los headers corren todo el largo), para que entren los Dupont hembra por debajo. Un tope frena el módulo y un poste de la tapa lo aprieta desde arriba.
- Pared izquierda: 2 × PG7 (Ø 12,5) para entrada de 220 V y salida a la bomba. Frente zona baja: 1 × PG7 para flotantes, DHT22 y 5 V del Zigbee.
- Pared derecha: ventana USB-C 12 × 7 alineada con el conector y agujero Ø 6,6 para el SMA de pasamuro de la antena del 32U, lejos de los cables (`SMA = 0` lo elimina si tu módulo tiene antena impresa).
- Tapa con labio de centrado, 4 tornillos M3 en las esquinas (`SCREW_HOLE = 2.6` autorroscante, `4.0` para inserto térmico),
  5 ranuras de ventilación de 2 mm sobre la fuente y rótulos en bajorrelieve.

## Impresión sugerida
PETG o ASA (PLA se ablanda al sol o cerca de la bomba), 0,2 mm, 3 perímetros, 25 % de relleno, sin soportes salvo los agujeros de las paredes, que puentean bien.
Pensado para uso bajo techo: no es estanco. Si va a la intemperie hay que sumar burlete en la tapa y sacar las ranuras.

> 220 V: el gabinete separa las zonas pero no reemplaza la protección eléctrica. Disyuntor diferencial aguas arriba,
> tierra a la bomba y prensaestopas bien ajustados para que nadie tire del cable desde afuera.
