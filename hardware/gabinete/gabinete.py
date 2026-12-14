"""Gabinete imprimible para el controlador de la bomba de aguas grises.

Contenido: fuente AC-DC 220 V -> 5 V, ESP32 DevKitC V4 (WROOM-32U) y modulo rele de 1 canal.
Genera base y tapa en STEP (para importar en Fusion 360) y STL (para imprimir).

    ~/.venvs/cad/bin/python gabinete.py

Todas las medidas en mm. Las de las placas salen de la foto con grilla de 1 cm:
verificalas con calibre y cambia solo este bloque de parametros.
"""
import cadquery as cq

# ---------------- placas (medir con calibre) ----------------
# Leido de IMG_7853 (grilla de 1 cm, ~12,1 px/mm). Error esperable +-0,5 mm.
PSU = (29.5, 18.5, 18.0)          # fuente: largo, ancho de la PCB, alto (alto estimado, no se ve en la foto)
PSU_TAB = 3.0                     # terminales planos que salen del lado largo (AC a la izquierda, 5 V a la derecha)
RELAY = (34.0, 26.5, 19.0)        # modulo rele: largo, ancho, alto (sobre la placa)
RELAY_HOLES = (29.7, 21.5)        # distancia entre centros de los agujeros M3 (x, y)
RELAY_PINS_Y = 15.4               # centro de la tira VCC/GND/IN medido desde el borde y=0 del modulo
RELAY_PINS_OUT = 6.0              # cuanto sobresalen los pines macho horizontales
ESP = (55.5, 28.5)                # DevKitC V4: largo total (con el modulo que sobresale), ancho con los headers
ESP_OVERHANG = 5.8                # el modulo WROOM sobresale de la PCB en la punta opuesta al USB
ESP_PCB_T = 1.6
ESP_MOD_T = 3.1                   # alto del blindaje del modulo sobre la PCB
ESP_LIFT = 25.0                   # altura de la PCB sobre el piso: pines macho + Dupont hembra abajo

# ---------------- caja ----------------
WALL = 2.5
FLOOR = 2.5
HV_X = 52.0                       # largo interior zona 220 V (fuente + rele)
LV_X = 62.0                       # largo interior zona baja tension (ESP32)
DIV_T = 2.0                       # tabique de separacion
IN_Y = 66.0
IN_H = 38.0
FIT = 0.5                         # juego alrededor de cada placa

# ---------------- agujeros ----------------
PG7 = 12.5                        # agujero para prensaestopas PG7 (cable 3-6.5 mm)
SMA = 6.6                         # SMA hembra de pasamuro para la antena del WROOM-32U (0 = sin agujero)
USB_W, USB_H = 12.0, 7.0          # ventana USB-C
SCREW_HOLE = 2.6                  # M3 autorroscante en plastico (o 4.0 para inserto termico)
LID_T = 3.0

OUT_X = WALL + HV_X + DIV_T + LV_X + WALL
OUT_Y = WALL + IN_Y + WALL
OUT_Z = FLOOR + IN_H

# coordenadas interiores: x=0 pared izquierda (220 V), y=0 pared frontal, z=0 piso
def box(x, y, z, sx, sy, sz):
    return cq.Workplane().box(sx, sy, sz, centered=False).translate((x, y, z))

def cyl(x, y, z, d, h):
    return cq.Workplane().circle(d / 2).extrude(h).translate((x, y, z))

LV_X0 = HV_X + DIV_T

# ---------------- base ----------------
base = box(-WALL, -WALL, -FLOOR, OUT_X, OUT_Y, OUT_Z)
base = base.cut(box(0, 0, 0, HV_X, IN_Y, IN_H + 1))
base = base.cut(box(LV_X0, 0, 0, LV_X, IN_Y, IN_H + 1))

# torres de tornillo en las 4 esquinas (metidas en la pared)
CORNERS = [(1.5, 1.5), (HV_X + DIV_T + LV_X - 1.5, 1.5),
           (1.5, IN_Y - 1.5), (HV_X + DIV_T + LV_X - 1.5, IN_Y - 1.5)]
for cx, cy in CORNERS:
    base = base.union(cyl(cx, cy, 0, 7.0, IN_H))
    base = base.cut(cyl(cx, cy, IN_H - 12, SCREW_HOLE, 13))

# rele: 4 torres M3, bornera mirando a la pared izquierda (prensaestopas) y pines contra el tabique
RELAY_LIFT = 5.0
RLX, RLY = HV_X - 1.0 - RELAY[0], 4.0
for hx in ((RELAY[0] - RELAY_HOLES[0]) / 2, (RELAY[0] + RELAY_HOLES[0]) / 2):
    for hy in ((RELAY[1] - RELAY_HOLES[1]) / 2, (RELAY[1] + RELAY_HOLES[1]) / 2):
        base = base.union(cyl(RLX + hx, RLY + hy, 0, 6.0, RELAY_LIFT))
        base = base.cut(cyl(RLX + hx, RLY + hy, 0.5, SCREW_HOLE, RELAY_LIFT))
# ventana en el tabique para los 3 Dupont del rele (los pines salen horizontales hacia la zona baja)
pin_z = RELAY_LIFT + 1.6 + 1.25
base = base.cut(box(HV_X - 1, RLY + RELAY_PINS_Y - 5.5, pin_z - 3.5, DIV_T + 2, 11, 7))
# ventana para el 5 V / GND de la fuente
base = base.cut(box(HV_X - 1, 46.0, 14, DIV_T + 2, 8, 6))

# fuente: topes en las puntas cortas y en el lado largo sin terminales (no tiene agujeros)
pw, pd = PSU[0] + 2 * FIT, PSU[1] + 2 * FIT
PX, PY = 8.0, IN_Y - 8.0 - pd           # 8 mm atras para los terminales y los cables soldados
for fx in (PX - 2, PX + pw):
    base = base.union(box(fx, PY + 3, 0, 2, pd - 6, 7))
base = base.union(box(PX + 5, PY - 2, 0, pw - 10, 2, 7))

# ESP32: dos pilares entre las filas de pines (los headers corren todo el largo), bajo las dos
# puntas de la PCB; un tope frena el modulo y un poste de la tapa lo aprieta desde arriba
EX1 = LV_X0 + LV_X - 1.5             # borde USB a 1.5 mm de la pared derecha
EX0 = EX1 - ESP[0]                   # punta del modulo WROOM
EP0 = EX0 + ESP_OVERHANG             # donde empieza la PCB
EYC = IN_Y / 2 + 7.0               # corrido hacia atras: abajo pasan los Dupont del rele
blk_w = ESP[1] - 9.0                 # deja libres las dos filas de Dupont
for x0 in (EP0, EX1 - 6.0):
    base = base.union(box(x0, EYC - blk_w / 2, 0, 6.0, blk_w, ESP_LIFT))
base = base.union(box(EX0 - 2.5, EYC - blk_w / 2, 0, 2.0, blk_w, ESP_LIFT + ESP_PCB_T + 2.0))

# ---------------- agujeros en paredes ----------------
GZ = IN_H / 2 + 1.0
# pared izquierda: 220 V entrada (junto a la fuente) y salida a bomba (junto a la bornera del rele)
for gy in (IN_Y - 14.0, RLY + RELAY[1] / 2):
    base = base.cut(cq.Workplane("YZ").circle(PG7 / 2).extrude(WALL + 2)
                    .translate((-WALL - 1, gy, GZ)))
# pared derecha: USB-C y antena
usb_z = ESP_LIFT + ESP_PCB_T + 1.6
base = base.cut(cq.Workplane("YZ").rect(USB_W, USB_H).extrude(WALL + 2)
                .edges("|X").fillet(2.0).translate((LV_X0 + LV_X - 1, EYC, usb_z)))
if SMA:
    base = base.cut(cq.Workplane("YZ").circle(SMA / 2).extrude(WALL + 2)
                    .translate((LV_X0 + LV_X - 1, 12.0, GZ)))   # lejos de los Dupont del ESP32
# pared frontal: prensaestopas de sensores (flotantes, DHT22, 5 V del Zigbee)
base = base.cut(cq.Workplane("XZ").circle(PG7 / 2).extrude(-(WALL + 2))
                .translate((LV_X0 + LV_X / 2, -WALL - 1, GZ)))

# orejas para atornillar a la pared (tornillo 4 mm)
for ox, sgn in ((-WALL, -1), (OUT_X - WALL, 1)):
    ear = box(ox if sgn > 0 else ox - 10, IN_Y / 2 - 8, -FLOOR, 10, 16, 4)
    ear = ear.cut(cyl(ox + sgn * 5.5, IN_Y / 2, -FLOOR - 1, 4.5, 6))
    base = base.union(ear)

# ---------------- tapa ----------------
lid = box(-WALL, -WALL, IN_H, OUT_X, OUT_Y, LID_T)
# labio que centra la tapa dentro de cada zona
for zx0, zlen in ((0, HV_X), (LV_X0, LV_X)):
    lip = box(zx0 + 0.3, 0.3, IN_H - 3, zlen - 0.6, IN_Y - 0.6, 3) \
        .cut(box(zx0 + 1.8, 1.8, IN_H - 4, zlen - 3.6, IN_Y - 3.6, 5))
    lid = lid.union(lip)
for cx, cy in CORNERS:
    lid = lid.cut(cyl(cx, cy, IN_H - 4, 10.0, 4))          # despeje de la torre
    lid = lid.cut(cyl(cx, cy, IN_H - 1, 3.4, LID_T + 2))
    lid = lid.cut(cyl(cx, cy, IN_H + LID_T - 1.8, 6.2, 2))  # cabeza del tornillo
# poste que aprieta el modulo del ESP32 contra los pilares (0,3 mm de juego)
mod_top = ESP_LIFT + ESP_PCB_T + ESP_MOD_T
lid = lid.union(box(EX0 + 8, EYC - 4, mod_top + 0.3, 8, 8, IN_H - mod_top - 0.3))
# ventilacion sobre la fuente (ranuras de 2 mm: no entra un dedo)
for i in range(5):
    sx = PX + 5 + i * 6
    lid = lid.cut(box(sx, PY + 3, IN_H - 1, 2.0, pd - 6, LID_T + 2))
# rotulo en bajorrelieve
lid = lid.cut(cq.Workplane().text("220V", 6, 0.6).translate((HV_X / 2, 9, IN_H + LID_T - 0.6)))
lid = lid.cut(cq.Workplane().text("BOMBA GRISES", 5, 0.6)
              .translate((LV_X0 + LV_X / 2, IN_Y / 2, IN_H + LID_T - 0.6)))

if __name__ == "__main__":
    import os
    out = os.path.dirname(os.path.abspath(__file__))
    cq.exporters.export(base, os.path.join(out, "gabinete_base.step"))
    cq.exporters.export(lid, os.path.join(out, "gabinete_tapa.step"))
    cq.exporters.export(base, os.path.join(out, "gabinete_base.stl"), tolerance=0.05)
    # tapa dada vuelta para imprimir con la cara lisa en la cama
    flip = lid.rotate((0, 0, 0), (1, 0, 0), 180)
    cq.exporters.export(flip, os.path.join(out, "gabinete_tapa.stl"), tolerance=0.05)
    asm = cq.Assembly().add(base, name="base", color=cq.Color("gray")) \
        .add(lid, name="tapa", color=cq.Color("lightgray"))
    asm.save(os.path.join(out, "gabinete_ensamble.step"))
    bb = base.val().BoundingBox()
    print(f"exterior {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen + LID_T:.1f} mm (con orejas y tapa)")
    print("base valida:", base.val().isValid(), " tapa valida:", lid.val().isValid())
