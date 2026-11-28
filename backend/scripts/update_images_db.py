import asyncio
import asyncpg

async def update_urls():
    conn = await asyncpg.connect("postgresql://postgres:77537423Fa@127.0.0.1:5432/ecommerce_db")
    await conn.execute("UPDATE products SET image_url = '/static/products/' || slug || '.jpg';")
    await conn.execute(
        "UPDATE product_variants pv SET image_url = '/static/products/' || p.slug || '.jpg' FROM products p WHERE pv.product_id = p.id;"
    )
    rows = await conn.fetch("SELECT id, slug, image_url FROM products ORDER BY id;")
    for r in rows:
        print(f"{r['id']} | {r['slug']} -> {r['image_url']}")
    await conn.close()

if __name__ == "__main__":
    asyncio.run(update_urls())
