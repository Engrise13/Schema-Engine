from rich.console import Console
from rich.panel import Panel


def print_banner(console: Console) -> None:
    console.clear()
    console.print(Panel("Schema Engine", border_style="bold green"))
