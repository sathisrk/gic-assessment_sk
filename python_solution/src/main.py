"""Program entry point."""

from .cli import CLI


def main() -> None:
    CLI().run()


if __name__ == "__main__":  # pragma: no cover
    main()
