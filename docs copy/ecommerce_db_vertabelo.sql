-- Esquema de ecommerce_db según backend/db/init-local.sql y
-- backend/db/002_iot_schema.sql (incluye el estado final de pagos QR).

CREATE TABLE products (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL,
    slug VARCHAR(255) NOT NULL UNIQUE,
    descripcion TEXT,
    precio NUMERIC(12, 2) NOT NULL DEFAULT 0,
    marca VARCHAR(120),
    categoria VARCHAR(120),
    image_url TEXT,
    has_variants BOOLEAN NOT NULL DEFAULT FALSE,
    attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE product_variants (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    sku VARCHAR(120) UNIQUE,
    price NUMERIC(12, 2),
    stock INTEGER NOT NULL DEFAULT 0,
    variant_attributes JSONB NOT NULL DEFAULT '{}'::jsonb,
    image_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE leads (
    id BIGSERIAL PRIMARY KEY,
    whatsapp_id VARCHAR(80) NOT NULL UNIQUE,
    name VARCHAR(255),
    interaction_count INTEGER NOT NULL DEFAULT 0,
    is_ai_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE whatsapp_messages (
    id BIGSERIAL PRIMARY KEY,
    lead_id BIGINT REFERENCES leads(id) ON DELETE SET NULL,
    message_id VARCHAR(255),
    body TEXT NOT NULL DEFAULT '',
    direction VARCHAR(40),
    source VARCHAR(80),
    tokens_used INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    uuid UUID NOT NULL UNIQUE,
    lead_id BIGINT REFERENCES leads(id) ON DELETE SET NULL,
    items JSONB NOT NULL DEFAULT '[]'::jsonb,
    total NUMERIC(12, 2) NOT NULL DEFAULT 0,
    total_amount NUMERIC(12, 2) NOT NULL DEFAULT 0,
    status VARCHAR(40) NOT NULL DEFAULT 'pending',
    type VARCHAR(60) NOT NULL DEFAULT 'informal',
    payment_method VARCHAR(80),
    guest_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT REFERENCES orders(id) ON DELETE CASCADE,
    product_id BIGINT REFERENCES products(id) ON DELETE SET NULL,
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price NUMERIC(12, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE migrations (
    id BIGSERIAL PRIMARY KEY,
    migration VARCHAR(255) NOT NULL UNIQUE,
    batch INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE bnb_qr_payments (
    id BIGSERIAL PRIMARY KEY,
    code VARCHAR(100) UNIQUE,
    qr_id VARCHAR(100),
    external_qr_id VARCHAR(100),
    reference_id VARCHAR(100),
    amount NUMERIC(12, 2) NOT NULL DEFAULT 1.00,
    currency VARCHAR(10) NOT NULL DEFAULT 'BOB',
    gloss VARCHAR(100) NOT NULL,
    url TEXT,
    qr_image_base64 TEXT,
    status VARCHAR(30) NOT NULL DEFAULT 'PENDING',
    voucher_id VARCHAR(100),
    origin_name VARCHAR(255),
    source_bank_id VARCHAR(50),
    metadata JSONB,
    bnb_blob TEXT,
    expiration_date TIMESTAMP,
    payment_date TIMESTAMP,
    paid_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE iot_devices (
    device_id VARCHAR(80) PRIMARY KEY
        CHECK (device_id ~ '^[A-Za-z0-9][A-Za-z0-9_.:-]{0,79}$'),
    display_name VARCHAR(120) NOT NULL DEFAULT 'VoloBot IoT node',
    location VARCHAR(160),
    hardware_model VARCHAR(80),
    firmware_version VARCHAR(80),
    status VARCHAR(12) NOT NULL DEFAULT 'offline'
        CHECK (status IN ('online', 'offline')),
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_seen_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE iot_events (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(80) NOT NULL
        REFERENCES iot_devices(device_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    event_type VARCHAR(32) NOT NULL
        CHECK (event_type IN (
            'device_connected', 'device_disconnected',
            'person_in', 'person_out', 'speech_started', 'speech_ended'
        )),
    value NUMERIC(14, 3),
    unit VARCHAR(24),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(metadata) = 'object'),
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (value IS NULL OR value BETWEEN -1000000000 AND 1000000000)
);

CREATE TABLE iot_measurements (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(80) NOT NULL
        REFERENCES iot_devices(device_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    metric VARCHAR(24) NOT NULL
        CHECK (metric IN ('temperature', 'wifi_rssi', 'free_heap', 'audio_peak')),
    value NUMERIC(14, 3) NOT NULL,
    unit VARCHAR(12) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(metadata) = 'object'),
    measured_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (
        (metric = 'temperature' AND unit = 'C' AND value BETWEEN -40 AND 125) OR
        (metric = 'wifi_rssi' AND unit = 'dBm' AND value BETWEEN -127 AND 0) OR
        (metric = 'free_heap' AND unit = 'bytes' AND value BETWEEN 0 AND 4294967295) OR
        (metric = 'audio_peak' AND unit = 'level' AND value BETWEEN 0 AND 65535)
    )
);

CREATE INDEX idx_iot_events_device_time
    ON iot_events (device_id, occurred_at DESC);
CREATE INDEX idx_iot_events_type_time
    ON iot_events (event_type, occurred_at DESC);
CREATE INDEX idx_iot_measurements_device_metric_time
    ON iot_measurements (device_id, metric, measured_at DESC);
CREATE INDEX idx_iot_devices_status_last_seen
    ON iot_devices (status, last_seen_at DESC);
