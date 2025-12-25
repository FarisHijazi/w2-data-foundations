"""Configuration and path management for the data workflow."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Paths:
    """Centralized path configuration for the data project.

    Attributes:
        root: Project root directory
        raw: Immutable input data (never edit)
        cache: Downloaded/API responses (safe to delete)
        processed: Clean, typed outputs (safe to re-create)
        external: Reference data drops
    """

    root: Path
    raw: Path
    cache: Path
    processed: Path
    external: Path


def make_paths(root: Path) -> Paths:
    """Create a Paths instance with standard folder structure.

    Args:
        root: The project root directory

    Returns:
        Paths instance with all data subdirectories configured
    """
    data = root / "data"
    return Paths(
        root=root,
        raw=data / "raw",
        cache=data / "cache",
        processed=data / "processed",
        external=data / "external",
    )
