# Pinout — VoloBot AI (ESP32, MicroPython)

Cableado del firmware MicroPython actual. El modo predeterminado es Push-to-Talk:
se mantiene pulsado el botón mientras se habla. El montaje usa una placa ESP32 DevKit
de 38 pines, pantalla, dos micrófonos y botón; todavía no hay altavoz.

## Componentes de esta fase
1. ESP32 DevKit V1 de 38 pines, con MicroPython flasheado.
2. Pantalla LCD TFT 1.3" IPS 240×240 (controlador ST7789, SPI de 7 pines, sin pin CS).
3. Micrófono digital INMP441 por I2S para la voz y micrófono analógico MAX4466 en GPIO34 como
   referencia del ruido ambiente. El firmware lee el MAX4466 en reposo y usa su nivel para
   ajustar el umbral de la puerta de ruido aplicada al audio I2S.
4. Pulsador entre GPIO13 y GND, con pull-up interno (`BUTTON_PIN = 13`).

## Tabla de pines

| Periférico | Pin del módulo | Pin del ESP32 | Función |
| :--- | :--- | :--- | :--- |
| Pantalla ST7789 | GND | GND | Tierra |
| | VCC | 3V3 | Alimentación lógica |
| | SCL | GPIO 18 | SPI Clock (SCK) |
| | SDA | GPIO 23 | SPI Data (MOSI) |
| | RES | GPIO 21 | Reset |
| | DC | GPIO 27 | Data/Command |
| | BLK | 3V3 | Backlight |
| Mic MAX4466 (referencia ambiente) | VCC | 3V3 | Alimentar a 3,3 V (rango del ADC) |
| | GND | GND | Tierra común |
| | OUT | GPIO 34 | ADC1, solo entrada; lectura de nivel ambiente |
| Mic INMP441 (I2S, placa redonda; canal de voz) | VDD | 3V3 | Nunca a 5V |
| | GND | GND | Tierra |
| | L/R | GND | Canal izquierdo (mono); si queda al aire llegan ceros |
| | SCK | GPIO 32 | BCLK |
| | WS | GPIO 25 | LRCLK |
| | SD | GPIO 33 | Datos del micrófono |
| Pulsador | terminal 1 | GPIO 13 | Push-to-Talk, pull-up interno |
| | terminal 2 | GND | El botón conecta GPIO13 a tierra al pulsarse |

Los dos micrófonos se cablean a la vez en pines distintos. El INMP441 capta la voz; el MAX4466
sirve como referencia del ruido ambiente. El MAX no cancela ruido ni identifica voz por sí mismo:
el firmware calcula un umbral adaptativo y atenúa bloques de audio I2S que quedan por debajo de él.
Los módulos vienen sin pines; hay que soldarlos.

## Conteo de personas y temperatura del ESP32

La cámara IP y VisionAI envían al backend los cruces de la línea virtual. El backend guarda los
eventos y difunde las entradas, salidas y ocupación actual por WebSocket. El ESP32 recibe esos
totales y los muestra en la franja inferior de la pantalla cuando está en reposo. Al reconectarse,
recibe una instantánea del conteo guardado; el video nunca se envía al microcontrolador.

La lectura térmica usa el sensor interno del chip ESP32, por lo que no ocupa pines ni requiere un
componente adicional. El firmware la toma cada **5 segundos**, muestra el valor en el panel y la
incluye en la telemetría que se guarda cada **15 segundos**. Es una lectura orientativa de la
temperatura del chip para observar tendencias; no mide la temperatura ambiente ni sustituye una
protección térmica calibrada o un sensor externo.

## Advertencias
- El módulo ST7789 de 7 pines no tiene `CS`: queda a tierra de fábrica y
  escucha todo en GPIO18/GPIO23. No comparas esos pines con ningún otro
  periférico SPI.
- `MIC_TYPE = "i2s"` mantiene al INMP441 como canal principal de voz. El MAX4466 se lee en
  paralelo desde GPIO34 como referencia para el umbral adaptativo.
- `machine.I2S` requiere una build de MicroPython para ESP32 con soporte de
  I2S habilitado (estándar en las builds genéricas "esp32-generic" desde
  ~v1.19). Si el `import I2S` falla, hay que reflashear con una build que lo
  incluya.

## Pendiente para cuando haya altavoz
Agregar amplificador I2S (p. ej. MAX98357A) en un segundo bus I2S, un nuevo
módulo `speaker_io.py`, y el TTS en el backend. No afecta lo que ya está
armado.
