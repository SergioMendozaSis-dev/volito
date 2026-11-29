-- Catálogo de desarrollo para VoloFinal: 12 modelos comerciales reales.
-- Precios de referencia consultados el 2026-11-28; stock ficticio local.
-- Variantes comerciales reales y SKU LOCAL-* para inventario de prueba.
-- El archivo puede ejecutarse varias veces sin duplicar productos ni variantes.

BEGIN;

INSERT INTO products (
    nombre,
    slug,
    descripcion,
    precio,
    marca,
    categoria,
    image_url,
    has_variants,
    attributes
)
VALUES
    (
        'ASUS Dual GeForce RTX 4070 SUPER 12GB',
        'asus-dual-geforce-rtx-4070-super-12gb',
        'Tarjeta gráfica ASUS Dual GeForce RTX 4070 SUPER con 12 GB GDDR6X, 7168 núcleos CUDA, bus de memoria de 192 bits y conexión PCI Express 4.0. Recomendada para gaming, creación de contenido y cargas de trabajo de IA compatibles.',
        6674.40,
        'ASUS',
        'Tarjetas gráficas',
        '/static/products/nvidia-geforce-rtx-4070-super-12gb.jpg',
        TRUE,
        '{"modelo":"DUAL-RTX4070S-12G","memoria":"12 GB GDDR6X","nucleos_cuda":7168,"bus_memoria":"192 bits","fuente_especificaciones":"https://www.asus.com/latin/motherboards-components/graphics-cards/dual/dual-rtx4070s-12g/techspec/","fuente_precio":"https://overcitybolivia.com/shop-single.php?dato1=139","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'AMD Ryzen 7 7800X3D',
        'amd-ryzen-7-7800x3d',
        'Procesador de escritorio AMD Ryzen 7 7800X3D para socket AM5. Cuenta con 8 núcleos y 16 hilos, frecuencia boost de hasta 5.0 GHz y 96 MB de caché L3 con AMD 3D V-Cache. No incluye solución térmica en la versión boxed.',
        5650.00,
        'AMD',
        'Procesadores',
        '/static/products/amd-ryzen-7-7800x3d.jpg',
        TRUE,
        '{"modelo":"100-100000910WOF","socket":"AM5","nucleos":8,"hilos":16,"frecuencia_boost":"hasta 5.0 GHz","cache_l3":"96 MB","fuente_especificaciones":"https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-7-7800x3d.html","fuente_precio":"https://msrcomputersbolivia.com/products/amd-ryzen-7-7800x3d","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Corsair Vengeance RGB DDR5 32GB (2x16GB) 6000MT/s',
        'corsair-vengeance-rgb-ddr5-32gb-6000',
        'Kit de memoria Corsair Vengeance RGB DDR5 de 32 GB, compuesto por dos módulos de 16 GB y velocidad de 6000 MT/s. Incluye disipadores de aluminio e iluminación RGB; la compatibilidad con XMP o EXPO depende del kit y de la placa madre.',
        5400.00,
        'Corsair',
        'Memoria RAM',
        '/static/products/ram-corsair-vengeance-32gb-ddr5.jpg',
        TRUE,
        '{"capacidad":"32 GB (2x16 GB)","tipo":"DDR5","velocidad":"6000 MT/s","fuente_especificaciones":"https://www.corsair.com/ww/en/c/memory/ddr5","fuente_precio":"https://msrcomputers.framer.website/products/cd532g60","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'LG UltraGear 27GP850-B 27 pulgadas QHD 165Hz',
        'lg-ultragear-27gp850-b-qhd-165hz',
        'Monitor gaming LG UltraGear 27GP850-B de 27 pulgadas con resolución QHD 2560x1440, panel Nano IPS, frecuencia nativa de 165 Hz (overclock hasta 180 Hz), respuesta de 1 ms GtG, HDR400, NVIDIA G-SYNC Compatible y AMD FreeSync Premium.',
        2890.00,
        'LG',
        'Monitores',
        '/static/products/monitor-lg-ultragear-27-165hz.jpg',
        TRUE,
        '{"modelo":"27GP850-B","pantalla":"27 pulgadas QHD 2560x1440 Nano IPS","frecuencia":"165 Hz (180 Hz OC)","respuesta":"1 ms GtG","fuente_especificaciones":"https://www.lg.com/es/monitores/monitores-ultragear-gaming/27gp850-b/","fuente_precio":"https://www.boliviastreams.com/volta/catalogo.html","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Logitech MX Master 3S Grafito',
        'logitech-mx-master-3s-grafito',
        'Mouse inalámbrico Logitech MX Master 3S en color grafito. Incluye sensor óptico de hasta 8000 DPI con seguimiento sobre cristal, clics silenciosos, rueda electromagnética MagSpeed y conexión Bluetooth o receptor Logi Bolt.',
        1413.00,
        'Logitech',
        'Mouse',
        '/static/products/mouse-logitech-mx-master-3s.jpg',
        TRUE,
        '{"modelo":"MX Master 3S","color":"Grafito","sensor":"hasta 8000 DPI","conectividad":"Bluetooth y Logi Bolt","fuente_especificaciones":"https://www.logitech.com/es-mx/shop/p/mx-master-3s.910-007502","fuente_precio":"https://tecshop.com.bo/producto/mouse-logitech-mx-master-3s","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Keychron K2 Version 2 Teclado Mecánico Inalámbrico',
        'keychron-k2-v2-teclado-mecanico-inalambrico',
        'Teclado mecánico inalámbrico Keychron K2 Version 2 con distribución compacta 75% y 84 teclas. Se conecta por Bluetooth 5.1 a hasta tres dispositivos o por USB-C, y es compatible con macOS, Windows, Linux, iOS y Android.',
        729.00,
        'Keychron',
        'Teclados',
        '/static/products/teclado-mecanico-keychron-k2-v2.jpg',
        TRUE,
        '{"modelo":"K2 Version 2","distribucion":"75%, 84 teclas","conectividad":"Bluetooth 5.1 y USB-C","bateria":"4000 mAh","fuente_especificaciones":"https://www.keychron.com/collections/mechanical-keyboards/products/keychron-k2-wireless-mechanical-keyboard","fuente_precio":"https://www.ubuy.com.bo/es/product/1DT0VEI-keychron-k2-wireless-mechanical-keyboard-with-white-led-backlit-gateron-blue-switch-wired-usb-anti-ghosting-84-key-n-key-rollover-bluetooth-gaming-key","precio_referencia_nota":"El precio publicado no incluye envío ni cargos de importación.","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'ASUS Dual GeForce RTX 4060 OC Edition 8GB',
        'asus-dual-geforce-rtx-4060-oc-8gb',
        'Tarjeta gráfica ASUS Dual GeForce RTX 4060 OC Edition con 8 GB GDDR6, 3072 núcleos CUDA y bus de 128 bits. Compatible con PCI Express 4.0, incluye salidas HDMI 2.1a y DisplayPort 1.4a; el modelo OC alcanza hasta 2535 MHz en modo OC.',
        4062.00,
        'ASUS',
        'Tarjetas gráficas',
        'https://cdn.multitronic.fi/images/prod/B/E/90YV0JC0-M0NA00-3.webp',
        TRUE,
        '{"modelo":"DUAL-RTX4060-O8G","memoria":"8 GB GDDR6","nucleos_cuda":3072,"bus_memoria":"128 bits","fuente_especificaciones":"https://www.asus.com/latin/motherboards-components/graphics-cards/dual/dual-rtx4060-o8g/techspec/","precio_referencia_nota":"Precio local de referencia para pruebas; verificar disponibilidad.","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'AMD Ryzen 5 7600X',
        'amd-ryzen-5-7600x',
        'Procesador AMD Ryzen 5 7600X de escritorio para socket AM5, arquitectura Zen 4, 6 núcleos y 12 hilos. Funciona a 4.7 GHz de base y alcanza hasta 5.3 GHz boost; requiere un cooler compatible, que no viene incluido en la versión boxed.',
        2560.00,
        'AMD',
        'Procesadores',
        'https://artline.ua/storage/images/products/10991/gallery/135707/1400_gallery_1674731361779567_0.webp',
        TRUE,
        '{"modelo":"Ryzen 5 7600X","socket":"AM5","nucleos":6,"hilos":12,"frecuencia_base":"4.7 GHz","frecuencia_boost":"hasta 5.3 GHz","fuente_especificaciones":"https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-5-7600x.html","fuente_precio":"https://puntotecnologic.com/products/ryzen-5-7600x","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Samsung 990 PRO SSD NVMe PCIe 4.0',
        'samsung-990-pro-nvme-pcie4',
        'Unidad SSD interna Samsung 990 PRO en formato M.2 2280 con interfaz PCIe 4.0 x4 y NVMe 2.0. Disponible en el seed en capacidades de 1 TB y 2 TB; ofrece lectura secuencial de hasta 7450 MB/s y escritura de hasta 6900 MB/s.',
        2260.00,
        'Samsung',
        'Almacenamiento',
        'https://m.media-amazon.com/images/I/612Z9aQdaSL.jpg',
        TRUE,
        '{"modelo":"990 PRO","interfaz":"PCIe Gen 4.0 x4, NVMe 2.0","formato":"M.2 2280","lectura_maxima":"7450 MB/s","escritura_maxima":"6900 MB/s","capacidades_disponibles":["1 TB","2 TB"],"fuente_especificaciones":"https://download.semiconductor.samsung.com/resources/data-sheet/Samsung_NVMe_SSD_990_PRO_Datasheet_Rev.1.0_10129514049640.pdf","fuente_precio":"https://puntotecnologic.com/products/evo-990-pro-1-tb","precio_referencia_nota":"Precio de 1 TB observado en Bolivia; la publicación estaba agotada al consultarla.","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Logitech G502 X LIGHTSPEED Mouse Inalámbrico',
        'logitech-g502-x-lightspeed',
        'Mouse gaming inalámbrico Logitech G502 X LIGHTSPEED con sensor HERO 44K, conectividad LIGHTSPEED, interruptores híbridos LIGHTFORCE y 13 controles programables. El seed incluye las opciones de color negro y blanco.',
        2045.00,
        'Logitech G',
        'Mouse gaming',
        'https://store.logitech.tw/cdn/shop/files/G502XLS_EC_-1.jpg?v=1770259311&width=1220',
        TRUE,
        '{"modelo":"G502 X LIGHTSPEED","sensor":"HERO 44K","conectividad":"LIGHTSPEED inalámbrica","interruptores":"LIGHTFORCE híbridos","controles_programables":13,"colores_disponibles":["Negro","Blanco"],"fuente_especificaciones":"https://www.logitechg.com/en-us/shop/p/g502-x-wireless-lightforce","fuente_precio":"https://tecshop.com.bo/producto/mouse-logitech-g502-x-lightspeed-negro-g502-x-lightspeed-negro","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'HyperX Cloud III Wireless Audífonos Gaming',
        'hyperx-cloud-iii-wireless',
        'Audífonos gaming inalámbricos HyperX Cloud III Wireless con conexión de 2.4 GHz, transductores de 53 mm y batería de hasta 120 horas según el fabricante. Incluye micrófono desmontable y controles integrados para juego y comunicación.',
        1890.00,
        'HyperX',
        'Audífonos',
        'https://img.game-news24.com/2023/08/HyperX-reveals-its-new-Cloud-III-Wireless-Headset.jpeg',
        TRUE,
        '{"modelo":"Cloud III Wireless","conectividad":"2.4 GHz inalámbrica","transductores":"53 mm","bateria":"hasta 120 horas declaradas por el fabricante","fuente_especificaciones":"https://hyperx.com/products/hyperx-cloud-iii-wireless-gaming-headset","precio_referencia_nota":"Precio local estimado para pruebas; este modelo fue reemplazado por una generación posterior.","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    ),
    (
        'Elgato Stream Deck MK.2 Controlador de 15 Teclas',
        'elgato-stream-deck-mk2-15-teclas',
        'Controlador Elgato Stream Deck MK.2 con 15 teclas LCD personalizables para ejecutar macros, cambiar escenas y controlar aplicaciones. Se conecta por USB y es compatible con Windows y macOS. El seed incluye las ediciones negra y blanca.',
        1750.00,
        'Elgato',
        'Streaming',
        'https://s3.us-east-1.amazonaws.com/product-image-bucket-prod-us/598719-Product-1-I-637974606177326353.jpg',
        TRUE,
        '{"modelo":"Stream Deck MK.2","teclas":"15 LCD personalizables","interfaz":"USB 2.0","colores_disponibles":["Negro","Blanco"],"fuente_especificaciones":"https://help.elgato.com/hc/en-us/articles/18208816152333-Elgato-Stream-Deck-MK-2-Technical-Specifications","precio_referencia_nota":"Precio local de referencia para pruebas.","precio_referencia_fecha":"2026-11-28","stock_local_demo":true}'::jsonb
    )
ON CONFLICT (slug) DO UPDATE
SET image_url = COALESCE(products.image_url, EXCLUDED.image_url);

INSERT INTO product_variants (
    product_id,
    sku,
    price,
    stock,
    variant_attributes,
    image_url
)
SELECT p.id, v.sku, COALESCE(v.price, p.precio), v.stock, v.variant_attributes::jsonb,
       COALESCE(v.image_url, p.image_url)
FROM products AS p
JOIN (
    VALUES
        ('asus-dual-geforce-rtx-4070-super-12gb', 'LOCAL-ASUS-RTX4070S-001', 6674.40, 3, '{"edicion":"Dual","color":"Negro"}', NULL),
        ('asus-dual-geforce-rtx-4070-super-12gb', 'LOCAL-ASUS-RTX4070S-OC-002', 6999.00, 2, '{"edicion":"Dual OC","color":"Negro"}', NULL),
        ('amd-ryzen-7-7800x3d', 'LOCAL-AMD-7800X3D-001', NULL, 5, '{"modelo":"AMD Ryzen 7 7800X3D boxed"}', NULL),
        ('corsair-vengeance-rgb-ddr5-32gb-6000', 'LOCAL-CORSAIR-DDR5-32-001', NULL, 8, '{"configuracion":"2x16 GB, 6000 MT/s","color":"Negro"}', NULL),
        ('corsair-vengeance-rgb-ddr5-32gb-6000', 'LOCAL-CORSAIR-DDR5-32-WHITE-002', NULL, 3, '{"configuracion":"2x16 GB, 6000 MT/s","color":"Blanco"}', 'https://files.pccasegear.com/images/CMH32GX5M2B6000C30W-add1.jpg'),
        ('lg-ultragear-27gp850-b-qhd-165hz', 'LOCAL-LG-27GP850-001', NULL, 4, '{"modelo":"27GP850-B, 27 pulgadas"}', NULL),
        ('logitech-mx-master-3s-grafito', 'LOCAL-LOGI-MX3S-001', NULL, 10, '{"color":"Grafito"}', NULL),
        ('logitech-mx-master-3s-grafito', 'LOCAL-LOGI-MX3S-PALE-002', NULL, 4, '{"color":"Gris claro"}', 'https://ddtech.mx/assets/uploads/9b10019b6cd3cdb816926b6450b1ce31.jpg'),
        ('keychron-k2-v2-teclado-mecanico-inalambrico', 'LOCAL-KEYCHRON-K2V2-001', NULL, 4, '{"version":"K2 Version 2","switch":"Marrón","retroiluminacion":"RGB"}', NULL),
        ('keychron-k2-v2-teclado-mecanico-inalambrico', 'LOCAL-KEYCHRON-K2V2-RED-002', NULL, 3, '{"version":"K2 Version 2","switch":"Rojo","retroiluminacion":"RGB"}', NULL),
        ('keychron-k2-v2-teclado-mecanico-inalambrico', 'LOCAL-KEYCHRON-K2V2-BLUE-003', NULL, 2, '{"version":"K2 Version 2","switch":"Azul","retroiluminacion":"RGB"}', NULL),
        ('asus-dual-geforce-rtx-4060-oc-8gb', 'LOCAL-ASUS-RTX4060-OC-001', NULL, 6, '{"edicion":"Dual OC","memoria":"8 GB GDDR6"}', NULL),
        ('amd-ryzen-5-7600x', 'LOCAL-AMD-7600X-001', NULL, 5, '{"presentacion":"Boxed"}', NULL),
        ('samsung-990-pro-nvme-pcie4', 'LOCAL-SAMSUNG-990PRO-1TB-001', 2260.00, 7, '{"capacidad":"1 TB","modelo":"MZ-V9P1T0BW"}', NULL),
        ('samsung-990-pro-nvme-pcie4', 'LOCAL-SAMSUNG-990PRO-2TB-002', 3680.00, 4, '{"capacidad":"2 TB","modelo":"MZ-V9P2T0BW"}', NULL),
        ('logitech-g502-x-lightspeed', 'LOCAL-LOGI-G502X-BLACK-001', NULL, 5, '{"color":"Negro"}', NULL),
        ('logitech-g502-x-lightspeed', 'LOCAL-LOGI-G502X-WHITE-002', NULL, 3, '{"color":"Blanco"}', NULL),
        ('hyperx-cloud-iii-wireless', 'LOCAL-HYPERX-CLOUD3-WL-001', NULL, 5, '{"color":"Negro y rojo","conexion":"2.4 GHz"}', NULL),
        ('elgato-stream-deck-mk2-15-teclas', 'LOCAL-ELGATO-SD-MK2-BLACK-001', NULL, 3, '{"color":"Negro"}', NULL),
        ('elgato-stream-deck-mk2-15-teclas', 'LOCAL-ELGATO-SD-MK2-WHITE-002', NULL, 2, '{"color":"Blanco"}', 'https://img.pchome.com.tw/cs/items/DGAFBDA900G27YR/000001_1676872191.jpg')
) AS v(slug, sku, price, stock, variant_attributes, image_url)
  ON p.slug = v.slug
ON CONFLICT (sku) DO UPDATE
SET image_url = COALESCE(product_variants.image_url, EXCLUDED.image_url);

-- Completa los atributos de variantes que ya existían en el seed inicial.
UPDATE product_variants
SET variant_attributes = '{"edicion":"Dual","color":"Negro"}'::jsonb
WHERE sku = 'LOCAL-ASUS-RTX4070S-001';

UPDATE product_variants
SET variant_attributes = '{"configuracion":"2x16 GB, 6000 MT/s","color":"Negro"}'::jsonb
WHERE sku = 'LOCAL-CORSAIR-DDR5-32-001';

UPDATE product_variants
SET variant_attributes = '{"color":"Grafito"}'::jsonb
WHERE sku = 'LOCAL-LOGI-MX3S-001';

UPDATE product_variants
SET variant_attributes = '{"version":"K2 Version 2","switch":"Marrón","retroiluminacion":"RGB"}'::jsonb,
    stock = 4
WHERE sku = 'LOCAL-KEYCHRON-K2V2-001';

COMMIT;
