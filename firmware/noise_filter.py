"""Mide el ruido ambiente con el MAX4466 y calcula un umbral de referencia.

El MAX4466 no cancela ruido acústicamente. El nivel y el umbral calculado se
reportan al dashboard; el firmware no los aplica al audio capturado por INMP441.
"""

import time
from machine import ADC, Pin

import config


class AmbientNoiseFilter:
    def __init__(self):
        self._adc = None
        self.level = 0
        self.noise_floor = None
        self.threshold = config.AMBIENT_NOISE_GATE_MIN_PEAK

    def init(self):
        self._adc = ADC(Pin(config.AMBIENT_NOISE_PIN))
        self._adc.atten(ADC.ATTN_11DB)

    def measure_level(self):
        """Devuelve el pico a pico del MAX4466 en ADC de 16 bits."""
        if self._adc is None:
            raise RuntimeError("El sensor MAX4466 no está inicializado")

        read = self._adc.read_u16
        low = 65535
        high = 0
        for _ in range(config.AMBIENT_NOISE_SAMPLES):
            value = read()
            if value < low:
                low = value
            if value > high:
                high = value
            time.sleep_us(100)
        return high - low

    def update(self):
        """Actualiza el piso de ruido y devuelve (nivel, umbral de referencia)."""
        self.level = self.measure_level()
        if self.noise_floor is None:
            self.noise_floor = self.level
        elif self.level > self.noise_floor:
            # Sigue con rapidez un aumento de ruido ambiente.
            self.noise_floor += max(1, (self.level - self.noise_floor) // 4)
        else:
            # Baja lentamente para no abrir el gate entre pausas breves.
            self.noise_floor -= max(1, (self.noise_floor - self.level) // 16)

        threshold = int(self.noise_floor * config.AMBIENT_NOISE_GATE_RATIO)
        self.threshold = max(
            config.AMBIENT_NOISE_GATE_MIN_PEAK,
            min(config.AMBIENT_NOISE_GATE_MAX_PEAK, threshold),
        )
        return self.level, self.threshold
