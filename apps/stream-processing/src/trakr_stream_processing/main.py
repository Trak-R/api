"""Entrypoint for stream processing."""

import asyncio

from trakr_core.logging import setup_logging

from trakr_stream_processing.app import app


def main() -> None:
    setup_logging()
    asyncio.run(app.run())


if __name__ == "__main__":
    main()
