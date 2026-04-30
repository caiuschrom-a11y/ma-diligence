"""ma-diligence CLI."""

from __future__ import annotations

from pathlib import Path

import click

from .dataroom import index_dataroom, load_index, save_index
from .qa import answer_question


@click.group()
def cli() -> None:
    """On-prem M&A due-diligence Q&A."""


@cli.command()
@click.argument("dataroom", type=click.Path(exists=True, path_type=Path))
@click.option("--out", type=click.Path(path_type=Path), default=Path("dataroom.idx"))
def index(dataroom: Path, out: Path) -> None:
    """Index a folder of M&A documents."""
    chunks = index_dataroom(dataroom)
    save_index(chunks, out)
    click.echo(f"indexed {len(chunks)} chunks → {out}")


@cli.command()
@click.option("--index", "index_path", type=click.Path(exists=True, path_type=Path), required=True)
@click.argument("question")
def ask(index_path: Path, question: str) -> None:
    """Ask a question against the indexed data-room."""
    chunks = load_index(index_path)
    click.echo(answer_question(question=question, chunks=chunks))


if __name__ == "__main__":
    cli()
