import asyncio
import sys
import os
import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn

# Asegurar path de importación del proyecto
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import db
from core.config import settings
from services.ai_engine import EmbeddingsEngine

app = typer.Typer(
    help="CLI de DarkoSync AI para gestión y sincronización masiva de inventario hacia RAG vectorial."
)
console = Console()

async def _sync_products_task(limit: int = None, category: str = None, dry_run: bool = False):
    """
    Tarea asíncrona que extrae productos de ecommerce_db y los indexa en bot_rag_db.
    """
    console.print("\n[bold cyan]🔄 Conectando a bases de datos PostgreSQL y cargando modelo NLP...[/bold cyan]")
    await db.connect_dbs()
    EmbeddingsEngine.load_model()

    try:
        # 1. Consultar productos de ecommerce_db
        query = "SELECT id, nombre, slug, marca, categoria, descripcion, attributes FROM products"
        params = []
        conditions = []

        if category:
            conditions.append("categoria ILIKE $1")
            params.append(f"%{category}%")

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY id ASC"

        if limit:
            query += f" LIMIT {limit}"

        async with db.ecommerce_pool.acquire() as conn:
            products = await conn.fetch(query, *params)

        total_prods = len(products)
        if total_prods == 0:
            console.print("[yellow]⚠️ No se encontraron productos para sincronizar con los filtros dados.[/yellow]")
            return

        console.print(f"[bold green]📦 Se encontraron {total_prods} productos para procesar.[/bold green]\n")

        # 2. Barra de progreso con Rich
        synced_count = 0
        error_count = 0

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Sincronizando catálogo con bot_rag_db...", total=total_prods)

            for prod in products:
                prod_id = prod['id']
                nombre = prod['nombre'] or 'Sin Nombre'
                cat = prod['categoria'] or 'General'
                marca = prod['marca'] or 'Genérica'
                desc = prod['descripcion'] or ''
                attrs = prod['attributes'] or ''

                text_to_vectorize = f"Producto: {nombre} | Marca: {marca} | Categoria: {cat} | Descripcion: {desc} | Atributos: {attrs}"

                if dry_run:
                    progress.update(task, advance=1, description=f"[yellow][DRY RUN] {nombre[:30]}...")
                    synced_count += 1
                    continue

                try:
                    # Inferencia de embedding en RAM
                    vector = await EmbeddingsEngine.generate_embedding_async(text_to_vectorize)
                    vector_str = "[" + ",".join(map(str, vector)) + "]"

                    upsert_query = """
                        INSERT INTO product_embeddings (product_id, nombre, categoria, embedding)
                        VALUES ($1, $2, $3, $4::vector)
                        ON CONFLICT (product_id) DO UPDATE 
                        SET embedding = EXCLUDED.embedding, nombre = EXCLUDED.nombre, 
                            categoria = EXCLUDED.categoria, updated_at = CURRENT_TIMESTAMP
                    """
                    async with db.rag_pool.acquire() as conn:
                        await conn.execute(upsert_query, prod_id, nombre, cat, vector_str)

                    synced_count += 1
                    progress.update(task, advance=1, description=f"[green]✓ {nombre[:30]}")

                except Exception as e:
                    error_count += 1
                    console.print(f"[red]❌ Error sincronizando producto ID={prod_id}: {e}[/red]")
                    progress.update(task, advance=1)

        console.print(f"\n[bold green]✨ Sincronización completada:[/bold green] {synced_count} exitosos, {error_count} fallidos.")

    finally:
        await db.disconnect_dbs()

@app.command("sync")
def sync(
    limit: int = typer.Option(None, "--limit", "-l", help="Límite máximo de productos a sincronizar."),
    category: str = typer.Option(None, "--category", "-c", help="Filtrar por categoría de producto."),
    dry_run: bool = typer.Option(False, "--dry-run", help="Simula el proceso sin escribir en la base de datos.")
):
    """
    Sincroniza el catálogo de ecommerce_db hacia el almacén vectorial bot_rag_db.
    """
    asyncio.run(_sync_products_task(limit=limit, category=category, dry_run=dry_run))

if __name__ == "__main__":
    app()
