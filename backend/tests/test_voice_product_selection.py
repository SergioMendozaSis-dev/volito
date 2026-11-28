from services.voice_service import VoiceService


def test_explicit_catalog_name_beats_unrelated_rag_products():
    catalog = [
        {"id": 1, "nombre": 'VoloBook Dev Pro 16"'},
        {"id": 2, "nombre": "Memoria RAM Corsair Vengeance 32GB (2x16GB) DDR5"},
    ]

    selected = VoiceService._match_explicit_catalog_product(
        "muéstrame de nuevo la Volobook Pro 16 y dime sus especificaciones",
        catalog,
    )

    assert selected == catalog[0]


def test_llm_slug_is_checked_before_partial_name_matches():
    products = [
        {"id": 1, "nombre": 'VoloBook Dev Pro 16"', "slug": "volobook-dev-pro-16"},
        {"id": 2, "nombre": "Memoria RAM Corsair Vengeance 32GB (2x16GB) DDR5", "slug": "ram-corsair"},
    ]

    selected = VoiceService._select_best_product_from_truth(
        "Volobook Pro 16",
        products,
        [{"slug": "volobook-dev-pro-16", "qty": 1}],
    )

    assert selected == products[0]


def test_product_selection_does_not_fall_back_to_first_rag_result():
    products = [
        {"id": 1, "nombre": "Memoria RAM Corsair Vengeance 32GB DDR5", "slug": "ram-corsair"},
        {"id": 2, "nombre": "Mouse Logitech G Pro", "slug": "mouse-logitech"},
    ]

    assert VoiceService._select_best_product_from_truth(
        "Busco una laptop para diseño",
        products,
        [],
    ) is None


def test_missing_or_invalid_product_price_does_not_break_voice_turn():
    assert VoiceService._format_product_price(None) == "Precio no disponible"
    assert VoiceService._format_product_price("not-a-price") == "Precio no disponible"
    assert VoiceService._format_product_price(1234.5) == "Bs. 1234.50"
