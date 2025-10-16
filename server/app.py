"""FastMCP server bootstrap module.

This file will host the FastMCP application entry point once the
implementation stories are tackled.  For the initial scaffolding
story we only define a placeholder structure so that import paths
exist and future agents know where to extend the server.
"""

from __future__ import annotations


def main() -> None:
    """Entry point placeholder for the FastMCP server.

    Later stories will wire FastMCP tools, transport configuration,
    and dependency injection here.  Keeping a callable main function
    also allows `uv run python app.py` to work immediately after the
    environment is bootstrapped.
    """

    raise NotImplementedError(
        "FastMCP server bootstrap not implemented. Follow upcoming stories."
    )


if __name__ == "__main__":
    main()
