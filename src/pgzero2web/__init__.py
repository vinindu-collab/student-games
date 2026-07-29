"""pgzero2web — package Pygame Zero games into browser-playable web builds."""

__version__ = "1.0.0"

from .builder import build, BuildError  # noqa: F401
from .server import serve  # noqa: F401

__all__ = ["build", "serve", "BuildError", "__version__"]
