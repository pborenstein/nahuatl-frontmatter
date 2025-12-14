"""Nahuatl Frontmatter - Shared frontmatter parsing for Obsidian vaults."""

from .parser import parse_file, parse_content
from .writer import update_frontmatter, write_frontmatter
from .obsidian import extract_tags, normalize_type

__version__ = "0.1.0"

__all__ = [
    "parse_file",
    "parse_content",
    "update_frontmatter",
    "write_frontmatter",
    "extract_tags",
    "normalize_type",
]
