"""Frontmatter parsing using python-frontmatter library."""

from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import frontmatter
import logging

logger = logging.getLogger(__name__)


def parse_file(file_path: str | Path) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    Parse frontmatter from a markdown file.

    Args:
        file_path: Path to the markdown file

    Returns:
        Tuple of (metadata dict, content without frontmatter)
        Returns (None, content) if no frontmatter or parse error

    Example:
        metadata, content = parse_file("note.md")
        if metadata:
            title = metadata.get("title", "")
    """
    file_path = Path(file_path)

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            post = frontmatter.load(f)
            return post.metadata if post.metadata else None, post.content
    except Exception as e:
        error_msg = str(e)
        # Provide actionable error message for common YAML issues
        if 'escape' in error_msg.lower() or 'unicode' in error_msg.lower():
            logger.error(
                f"YAML escape sequence error in {file_path}\n"
                f"  Error: {error_msg}\n"
                f"  Fix: Use single quotes (') instead of double quotes (\") for values with backslashes,\n"
                f"       or escape backslashes by doubling them (e.g., C:\\\\Users)"
            )
        else:
            logger.warning(f"Failed to parse frontmatter from {file_path}: {e}")

        # Fallback: return entire file as content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return None, f.read()
        except Exception as read_error:
            logger.error(f"Failed to read file {file_path}: {read_error}")
            return None, ""


def parse_content(content: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    Parse frontmatter from markdown content string.

    Args:
        content: Markdown content with optional frontmatter

    Returns:
        Tuple of (metadata dict, content without frontmatter)
        Returns (None, content) if no frontmatter or parse error

    Example:
        metadata, body = parse_content(markdown_text)
        tags = metadata.get("tags", [])
    """
    try:
        post = frontmatter.loads(content)
        return post.metadata if post.metadata else None, post.content
    except Exception as e:
        logger.warning(f"Failed to parse frontmatter from content: {e}")
        return None, content
