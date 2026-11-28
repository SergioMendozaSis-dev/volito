import asyncio

from routers import iot_router
from services.dashboard_html import get_darkosync_dashboard_html


class _Connection:
    def __init__(self, price=8950.0):
        self.query = ""
        self.price = price

    async def fetchrow(self, query, slug):
        self.query = query
        return {
            "slug": slug,
            "name": "VoloBook Dev Pro 16",
            "image_url": None,
            "price": self.price,
        }


class _Acquire:
    def __init__(self, connection):
        self.connection = connection

    async def __aenter__(self):
        return self.connection

    async def __aexit__(self, exc_type, exc, traceback):
        return False


class _Pool:
    def __init__(self, connection):
        self.connection = connection

    def acquire(self):
        return _Acquire(self.connection)


def test_product_image_uses_selected_variant_price_and_disables_stale_cache(monkeypatch):
    connection = _Connection(price=8950.0)
    captured_prices = []

    monkeypatch.setattr(iot_router.db, "ecommerce_pool", _Pool(connection))
    monkeypatch.setattr(
        iot_router.ImageOptimizer,
        "create_product_jpeg_240",
        lambda **kwargs: captured_prices.append(kwargs["price"]) or b"jpeg",
    )

    response = asyncio.run(
        iot_router.get_iot_product_image("volobook-dev-pro-16", display_price=2.0)
    )

    assert captured_prices == [2.0]
    assert "NULLS LAST" in connection.query
    assert response.body == b"jpeg"
    assert response.headers["cache-control"] == "no-store, max-age=0"


def test_simulator_preview_reloads_image_on_each_visual_event():
    html = get_darkosync_dashboard_html("test-token")

    assert "previewUrl.searchParams.set('_preview', Date.now().toString())" in html


def test_simulated_product_image_url_uses_the_event_price(monkeypatch):
    connection = _Connection(price=2.0)
    events = []

    async def broadcast_event(payload):
        events.append(payload)
        return 1

    async def send_image(*args, **kwargs):
        return 1

    def discard_task(coro):
        coro.close()

    monkeypatch.setattr(iot_router.db, "ecommerce_pool", _Pool(connection))
    monkeypatch.setattr(iot_router, "_build_base_url", lambda request: "http://testserver")
    monkeypatch.setattr(iot_router.iot_manager, "broadcast_event", broadcast_event)
    monkeypatch.setattr(iot_router.iot_manager, "send_image_to_devices", send_image)
    monkeypatch.setattr(iot_router.ImageOptimizer, "create_product_rgb565", lambda **kwargs: b"rgb565")
    monkeypatch.setattr(iot_router.asyncio, "create_task", discard_task)

    result = asyncio.run(
        iot_router.simulate_iot_event("product", request=None, slug="volobook-dev-pro-16")
    )

    assert result["clients_notified"] == 1
    assert events[0]["price"] == "Bs. 2.00"
    assert "&display_price=2.0" in events[0]["image_url"]
