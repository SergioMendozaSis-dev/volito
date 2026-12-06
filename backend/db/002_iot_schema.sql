\connect ecommerce_db

-- Registry for physical IoT nodes. Keep device identifiers stable and non-secret.
CREATE TABLE IF NOT EXISTS iot_devices (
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

-- Append-only operational events. Audio, video, transcripts, and tokens are not stored here.
CREATE TABLE IF NOT EXISTS iot_events (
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

-- Numeric telemetry is separated from event records for efficient time-series analysis.
CREATE TABLE IF NOT EXISTS iot_measurements (
    id BIGSERIAL PRIMARY KEY,
    device_id VARCHAR(80) NOT NULL
        REFERENCES iot_devices(device_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    metric VARCHAR(24) NOT NULL
        CHECK (metric IN ('temperature', 'wifi_rssi', 'free_heap', 'audio_peak', 'ambient_noise')),
    value NUMERIC(14, 3) NOT NULL,
    unit VARCHAR(12) NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(metadata) = 'object'),
    measured_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (
        (metric = 'temperature' AND unit = 'C' AND value BETWEEN -40 AND 125) OR
        (metric = 'wifi_rssi' AND unit = 'dBm' AND value BETWEEN -127 AND 0) OR
        (metric = 'free_heap' AND unit = 'bytes' AND value BETWEEN 0 AND 4294967295) OR
        (metric = 'audio_peak' AND unit = 'level' AND value BETWEEN 0 AND 65535) OR
        (metric = 'ambient_noise' AND unit = 'adc' AND value BETWEEN 0 AND 65535)
    )
);

CREATE INDEX IF NOT EXISTS idx_iot_events_device_time
    ON iot_events (device_id, occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_iot_events_type_time
    ON iot_events (event_type, occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_iot_measurements_device_metric_time
    ON iot_measurements (device_id, metric, measured_at DESC);
CREATE INDEX IF NOT EXISTS idx_iot_devices_status_last_seen
    ON iot_devices (status, last_seen_at DESC);

REVOKE ALL ON TABLE iot_devices, iot_events, iot_measurements FROM PUBLIC;
REVOKE ALL ON SEQUENCE iot_events_id_seq, iot_measurements_id_seq FROM PUBLIC;

-- The runtime application uses the prepared app role; schema changes run as the DB owner.
CREATE TABLE IF NOT EXISTS bnb_qr_payments (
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

ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS qr_id VARCHAR(100);
ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS qr_image_base64 TEXT;
ALTER TABLE bnb_qr_payments ADD COLUMN IF NOT EXISTS paid_at TIMESTAMP;
ALTER TABLE bnb_qr_payments ALTER COLUMN status TYPE VARCHAR(30);
