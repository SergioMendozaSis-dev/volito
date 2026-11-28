from services.voice_service import VoiceService
from services.image_optimizer import ImageOptimizer


def test_spoken_product_price_matches_catalog_for_prefix_and_suffix_formats():
    expected = "Bs. 4100.00"

    assert VoiceService._align_spoken_product_price(
        "Ese equipo cuesta 10200 Bs.", expected
    ) == "Ese equipo cuesta Bs. 4100.00."
    assert VoiceService._align_spoken_product_price(
        "El precio es Bs. 10,200.00.", expected
    ) == "El precio es Bs. 4100.00."


def test_spoken_product_price_replaces_unparseable_currency_amount():
    expected = "Bs. 4100.00"

    assert VoiceService._align_spoken_product_price(
        "El precio es diez mil doscientos bolivianos.", expected
    ) == "El precio del producto mostrado en pantalla es Bs. 4100.00."


def test_spoken_product_message_without_price_is_preserved():
    message = "Este equipo es adecuado para diseño y programación."

    assert VoiceService._align_spoken_product_price(message, "Bs. 4100.00") == message


def test_image_price_formatter_keeps_unavailable_price_clear():
    assert ImageOptimizer._format_price("Precio no disponible") == "Precio no disponible"
