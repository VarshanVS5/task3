"""Entry point for the Console Task Manager application."""

from src.cli import TaskManagerCLI


def main() -> None:
    """Launch the interactive console task manager."""
    cli = TaskManagerCLI()
    cli.run()


if __name__ == "__main__":
    main()
