"""CLI entry point using Typer."""
from __future__ import annotations

import asyncio

import typer

from config import settings

app = typer.Typer(help="Aftersales Agent Hub CLI")


@app.command()
def chat(
    user_key: str = typer.Option("cli:local", help="User key"),
    message: str = typer.Argument(..., help="Message to send"),
):
    """Send a message to the assistant and print the reply."""
    async def _run():
        # Lazy imports to avoid heavy startup when just asking for --help
        from workflows.graph import AssistantWorkflow
        wf = await AssistantWorkflow.instance()
        return await wf.run(user_key=user_key, user_input=message)

    reply = asyncio.run(_run())
    typer.echo(reply)


@app.command()
def health():
    """Check service config."""
    typer.echo(f"Model: {settings.OPENAI_MODEL}")
    typer.echo(f"DB: {settings.DATABASE_URL}")
    typer.echo(f"Chroma: {settings.CHROMA_PERSIST_DIR}")


if __name__ == "__main__":
    app()
