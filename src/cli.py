import typer
from .chapter_cleaner import chapter_cleaner

app = typer.Typer()
app.command()(chapter_cleaner)

if __name__ == "__main__":
    app()