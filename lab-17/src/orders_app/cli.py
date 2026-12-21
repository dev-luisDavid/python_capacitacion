import os
import httpx
import typer

app = typer.Typer()
API_URL = os.getenv("ORDERS_API_URL", "http://127.0.0.1:8000")


@app.command("listar")
def listar():
    r = httpx.get(f"{API_URL}/orders")
    r.raise_for_status()
    datos = r.json()
    if not datos:
        typer.echo("No hay órdenes.")
        return
    for o in datos:
        typer.echo(f"ID {o['id']}: {o['item']} (x{o['cantidad']})")


@app.command("crear")
def crear(item: str, cantidad: int = 1):
    r = httpx.post(
        f"{API_URL}/orders",
        json={"item": item, "cantidad": cantidad},
    )
    r.raise_for_status()
    typer.echo(f"Creada: {r.json()}")


@app.command("borrar")
def borrar(order_id: int):
    r = httpx.delete(f"{API_URL}/orders/{order_id}")
    r.raise_for_status()
    typer.echo(f"Orden {order_id} borrada.")


if __name__ == "__main__":
    app()
