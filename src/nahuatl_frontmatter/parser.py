"""Frontmatter parsing using python-frontmatter library."""

from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import frontmatter
import logging
import re
import warnings
import sys
import os
from io import StringIO
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# Suppress YAML warnings from frontmatter library
warnings.filterwarnings('ignore', category=UserWarning, module='frontmatter')
warnings.filterwarnings('ignore', category=Warning)


@contextmanager
def suppress_stderr():
    """Suppress stderr output at the file descriptor level (for C libraries).

    Uses fd 2 directly: C libraries write there whatever sys.stderr is, and
    sys.stderr.fileno() raises when stderr has been replaced (click's
    CliRunner, pytest capture), which made parse_content() return no
    frontmatter at all.
    """
    stderr_fd = 2
    old_stderr = os.dup(stderr_fd)
    devnull = os.open(os.devnull, os.O_WRONLY)
    try:
        os.dup2(devnull, stderr_fd)
        yield
    finally:
        os.dup2(old_stderr, stderr_fd)
        os.close(devnull)
        os.close(old_stderr)


def _sanitize_frontmatter(content: str) -> str:
    """
    Sanitize frontmatter YAML to handle common issues like unquoted colons.

    Args:
        content: Raw markdown content with frontmatter

    Returns:
        Content with sanitized frontmatter
    """
    # Check if content has frontmatter
    if not content.startswith('---'):
        logger.debug("No frontmatter found (doesn't start with ---)")
        return content

    # Split into frontmatter and body
    parts = content.split('---', 2)
    if len(parts) < 3:
        return content

    frontmatter_block = parts[1]
    body = parts[2]

    # Process each line of frontmatter
    lines = []
    for line in frontmatter_block.split('\n'):
        # Skip empty lines or comments
        if not line.strip() or line.strip().startswith('#'):
            lines.append(line)
            continue

        # Match key: value pattern
        match = re.match(r'^(\s*)([a-zA-Z_][a-zA-Z0-9_-]*)\s*:\s*(.*)$', line)
        if match:
            indent, key, value = match.groups()

            # If value contains a colon and isn't already quoted, quote it
            if ':' in value and not (
                (value.startswith('"') and value.endswith('"')) or
                (value.startswith("'") and value.endswith("'"))
            ):
                # Use double quotes, escape any existing double quotes in value
                escaped_value = value.replace('"', '\\"')
                logger.debug(f"Quoting value with colon: {key}: {value[:50]}")
                lines.append(f'{indent}{key}: "{escaped_value}"')
            else:
                lines.append(line)
        else:
            lines.append(line)

    # Reconstruct content (preserve original structure)
    sanitized_frontmatter = '\n'.join(lines)
    return '---' + sanitized_frontmatter + '---' + body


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
            content = f.read()

        # Sanitize frontmatter before parsing
        sanitized = _sanitize_frontmatter(content)

        # Suppress YAML error messages printed to stderr (C-level)
        with suppress_stderr():
            post = frontmatter.loads(sanitized)
            return post.metadata if post.metadata else None, post.content
    except Exception as e:
        error_msg = str(e)
        # Provide actionable error message for common YAML issues
        if 'escape' in error_msg.lower() or 'unicode' in error_msg.lower():
            logger.debug(
                f"YAML escape sequence error in {file_path}\n"
                f"  Error: {error_msg}\n"
                f"  Fix: Use single quotes (') instead of double quotes (\") for values with backslashes,\n"
                f"       or escape backslashes by doubling them (e.g., C:\\\\Users)"
            )
        else:
            logger.debug(f"Failed to parse frontmatter from {file_path}: {e}")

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
        # Sanitize frontmatter before parsing
        sanitized = _sanitize_frontmatter(content)

        # Suppress YAML error messages printed to stderr (C-level)
        with suppress_stderr():
            post = frontmatter.loads(sanitized)
            return post.metadata if post.metadata else None, post.content
    except Exception as e:
        logger.debug(f"Failed to parse frontmatter from content: {e}")
        return None, content
