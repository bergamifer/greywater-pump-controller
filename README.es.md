# Controlador de bomba de aguas grises

[English](README.md) · [Español](README.es.md)

[![ESPHome CI](https://github.com/bergamifer/greywater-pump-controller/actions/workflows/ci.yml/badge.svg)](https://github.com/bergamifer/greywater-pump-controller/actions/workflows/ci.yml)
![ESPHome](https://img.shields.io/badge/firmware-ESPHome-000000)
![ESP32](https://img.shields.io/badge/MCU-ESP32--WROOM--32U-blue)
![Home Assistant](https://img.shields.io/badge/integración-Home%20Assistant-41BDF5)
![License](https://img.shields.io/badge/license-MIT-green)

Control remoto y a prueba de fallos de la **bomba de aguas grises** de una vivienda desde
[Home Assistant](https://www.home-assistant.io/), con hardware barato (un ESP32 y un módulo de relés) y firmware
declarativo en [ESPHome](https://esphome.io/). Sin nube y sin app propia.

![Arquitectura](docs/architecture.svg)

## Características

- **Encendido y apagado desde Home Assistant**, con descubrimiento automático por mDNS y API cifrada.
- **Apagado de seguridad por tiempo**: la bomba se apaga sola al cumplirse un tiempo máximo de marcha configurable
  (30 min por defecto, ajustable desde Home Assistant). El temporizador corre dentro del ESP32: si se cae el WiFi
  o Home Assistant, la bomba no queda funcionando en seco.
- **Fail-safe por diseño**: la carga va al contacto normalmente abierto y, tras un corte de luz, la bomba arranca
  **apagada** (`restore_mode: ALWAYS_OFF`). Nada se enciende solo.
- **Interfaz web local** en el propio equipo, para operar sin Home Assistant.
- **Estado legible**: sensor de texto `ENCENDIDA - bombeando` / `APAGADA - no bombea`.
- **Actualización OTA cifrada** y punto de acceso de rescate si falla el WiFi.
- Diagnóstico: señal WiFi, dirección IP, botón de reinicio.
- Tres canales de relé libres para ampliar (válvulas, sensores de nivel, etc.).

## Estado del proyecto

Prototipo de banco. El firmware se compila en CI en cada push. El temporizador de seguridad y el cableado de la
bomba **todavía no se probaron en la instalación final**: verificá la polaridad del relé y el timeout en el banco
antes de conectar una bomba.

## Hardware

| Pieza | Notas |
|---|---|
| Devkit ESP32-WROOM-32U | antena externa (U.FL) |
| Módulo de 4 relés | optoacoplado, bobina de 5 V, 10 A / 250 V nominal |
| Bomba | en el canal 1 del relé, contacto normalmente abierto |

### Asignación de pines

| Función | GPIO | Notas |
|---|---|---|
| Bomba (relé 1) | 32 | no es pin de arranque (*strapping*), no emite pulsos al bootear |
| Corte 5 V sensor Zigbee (relé 2, contacto NC) | 33 | |
| Burbujeador (relé 3) | 25 | futuro |
| Canal libre 4 | 26 | |
| DHT22 / flotante bajo / flotante alto | 27 / 18 / 19 | |
| LED de estado | 2 | parpadea ante problemas de WiFi/API |
| Entradas analógicas libres | 34, 35, 36, 39 | ADC1 (ADC2 no funciona con WiFi activo) |

### Ampliación 2026-12 (compilado, sin flashear)

![Conexionado del control](docs/conexionado-control.svg)

| Pieza | Conexión | Notas |
|---|---|---|
| DHT22 / AM2302 | DATA→GPIO27, +→3V3, −→GND | Sensor suelto: 10 kΩ DATA–3V3 |
| Flotante BAJO | GPIO18 y GND | Encima de la toma de la bomba. Abierto (o cable cortado) = nivel bajo → la bomba se apaga y no arranca |
| Flotante ALTO | GPIO19 y GND | Alarma de rebalse |
| Sensor de nivel Zigbee | **+5V → COM del relé 2, NC del relé 2 → + del sensor**; GND directo | En reposo el sensor tiene 5 V; el botón "Reiniciar sensor de nivel Zigbee" lo apaga 10 s |

- **Nivel continuo: el sensor Zigbee**, directo en HA (el ultrasonido propio se descartó el 2026-12-01).
- **Relé 3 (GPIO25) = "Burbujeador"**, reservado para un aireador futuro, contacto NO, lo maneja HA.
- **Cuándo bombear lo decide Home Assistant** (p. ej. vaciar ante lluvia fuerte). El firmware sólo
  mantiene las protecciones locales.
- El flotante bajo y el temporizador funcionan aunque se caiga HA o el WiFi.
- Alimentación: fuente de **5 V / 2 A** al pin 5V del devkit; de ahí salen relés y sensor Zigbee.

### Versión instalada: 1 relé + NTC, 2026-12-08 (flasheada y probada en placa)

Al final se armó con **un solo relé** (bomba). Los relés de corte del Zigbee, burbujeador y
canal 4 salieron del firmware; el sensor Zigbee toma 5 V directo de la fuente. La versión de
4 relés quedó descrita abajo como referencia.

| Pin | Uso |
|---|---|
| GPIO26 | relé de la bomba (NO) — IN4 |
| GPIO32 / 33 / 25 | Relé 1 / 2 / 3 (IN1–IN3), sin uso, expuestos en HA, arrancan apagados |
| GPIO27 | DHT22 → "Temperatura cámara" / "Humedad cámara" |
| GPIO34 | NTC 10k B3950: 3V3 — 10 kΩ — GPIO34 — NTC — GND → "Temperatura NTC" |

Probado en placa el 2026-12-08: flasheo por USB, luego OTA por WiFi; DHT22 (26,7 °C, 62 %) y
NTC (25,3 °C) leen valores coherentes. Relé cableado a la bomba: sin probar.

Sin flotantes (2026-12-08): no hay ninguno instalado, así que salieron del firmware junto con
el enclavamiento por nivel bajo. La bomba se puede prender siempre; sólo queda el tiempo
máximo de marcha. El nivel lo da el sensor Zigbee en HA. Pinout: `docs/pinout-devkitc-1rele.svg`.

### Pinout de soldadura (DevKitC V4 de 38 pines + placa de 4 relés), 2026-12-08

![Pinout](docs/pinout-devkitc-4reles.svg)

| Pata del DevKitC (contando desde la antena) | Cable |
|---|---|
| J2-1 · 3V3 | + del DHT22 |
| J2-7 / 8 / 9 / 10 · IO32 / 33 / 25 / 26 | IN1 / IN2 / IN3 sin uso (Relé 1/2/3) / IN4 bomba |
| J2-11 · IO27 | DATA del DHT22 |
| J2-14 · GND | GND del módulo de relés y − del DHT22 |
| J2-19 · 5V | +5V de la fuente y VCC del módulo de relés |
| J3-1 · GND | − de la fuente y − del sensor Zigbee |
| J3-7 · GND | común de los dos flotantes |
| J3-8 · IO19 | flotante ALTO |
| J3-9 · IO18 | flotante BAJO |

Borneras: K1 COM = fase, NO → bomba · K2 COM = 5V (puente desde el pin VCC del módulo), NC → + del sensor
Zigbee · K3 COM = fase, NO → burbujeador · K4 libre. El gabinete de `hardware/gabinete/` es para el relé de
1 canal: la placa de 4 no entra.

### Conexionado

![Diagrama de conexionado](docs/wiring.svg)

> **Seguridad eléctrica.** El relé declara 10 A, pero una bomba consume varias veces su corriente nominal al
> arrancar y las borneras del módulo son limitadas. Para bombas de más de ~1/2 HP, el relé debe comandar un
> **contactor**, no la bomba. El cableado de 220 V debe hacerlo una persona competente, con disyuntor diferencial
> y térmica, en gabinete cerrado.

## Puesta en marcha

Requisitos: Python 3 y [ESPHome](https://esphome.io/guides/installing_esphome).

```bash
git clone https://github.com/bergamifer/greywater-pump-controller.git
cd greywater-pump-controller/esphome

cp secrets.example.yaml secrets.yaml     # completar WiFi y claves
openssl rand -base64 32                  # usar el resultado como api_key

esphome run bomba.yaml --device /dev/ttyUSB0   # primera carga por USB
esphome run bomba.yaml                         # luego, OTA por WiFi
esphome logs bomba.yaml                        # logs por red
```

En Home Assistant el equipo aparece como **"Bomba aguas grises"** y pide la clave de API. Si Home Assistant pide
permiso para manejar dispositivos ESPHome, hay que aceptarlo: si no, las entidades quedan *Unavailable*. Hay una
tarjeta de ejemplo en [`docs/home-assistant/dashboard.yaml`](docs/home-assistant/dashboard.yaml).

### Polaridad del relé

`rele_invertido: "true"` (activo-bajo) es lo habitual en módulos de 4 canales con optoacoplador. Si el relé
conmuta al revés, cambiar esa constante en `esphome/bomba.yaml`.

### Apagado de seguridad

Ajustá **"Tiempo máximo de marcha"** (0-240 min; 0 = sin límite) desde Home Assistant o la página web del equipo. Al encender la
bomba arranca el temporizador; al apagarla, o al vencer el tiempo, se detiene. El valor sobrevive a reinicios.

## Estructura del repositorio

```
├── esphome/
│   ├── bomba.yaml              # firmware
│   └── secrets.example.yaml    # plantilla de credenciales (secrets.yaml no se versiona)
├── docs/
│   ├── architecture.svg
│   ├── wiring.svg
│   └── home-assistant/dashboard.yaml
├── .github/workflows/ci.yml    # valida y compila el firmware
├── CONTRIBUTING.md
└── LICENSE
```

## Roadmap

- [x] Apagado de seguridad por tiempo
- [x] CI: validar y compilar el firmware
- [x] Flotantes, DHT22, 5 V para el sensor Zigbee y relé de burbujeador — en YAML, falta probar en placa
- [ ] Probar en banco el temporizador y la polaridad del relé; fotos de la instalación
- [ ] Reserva de IP en el router y dashboard dedicado en Home Assistant

## Licencia

[MIT](LICENSE)
