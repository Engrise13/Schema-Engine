from rich.console import Console
from rich.panel import Panel
from rich.text import Text


def print_banner(console: Console) -> None:
    console.clear()
    console.print(Panel("Schema Engine", border_style="bold green"))


def print_argument(console: Console, label: str, value: str) -> None:
    console.print(Panel(Text(value), title=label, border_style="bold green"))
