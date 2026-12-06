-- Esquema de bot_rag_db según backend/db/init-local.sql.
-- product_id y order_uuid apuntan lógicamente a ecommerce_db,
-- pero no son claves foráneas porque las bases están separadas.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE product_embeddings (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL UNIQUE,
    nombre VARCHAR(255) NOT NULL,
    categoria VARCHAR(100),
    embedding vector(384),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE chat_history (
    id BIGSERIAL PRIMARY KEY,
    phone VARCHAR(50) NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders_sync (
    id BIGSERIAL PRIMARY KEY,
    order_uuid VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(50) NOT NULL,
    total NUMERIC(10, 2) NOT NULL,
    is_paid BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE product_sync_queue (
    id BIGSERIAL PRIMARY KEY,
    product_id BIGINT NOT NULL UNIQUE,
    nombre VARCHAR(255),
    categoria VARCHAR(255),
    vector_text TEXT NOT NULL,
    attempts INTEGER DEFAULT 0,
    error_log TEXT,
    next_retry_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_product_sync_retry_at
    ON product_sync_queue (next_retry_at);

-- La migración adicional del proyecto también crea este índice.
CREATE INDEX idx_product_sync_attempts
    ON product_sync_queue (attempts);
