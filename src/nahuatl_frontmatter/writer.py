"""Frontmatter writing with formatting preservation using ruamel.yaml."""

from pathlib import Path
from typing import Optional, Dict, Any
from io import StringIO
import logging
import yaml
from ruamel.yaml import YAML

logger = logging.getLogger(__name__)


def update_frontmatter(
    file_path: str | Path,
    updates: Dict[str, Any],
    preserve_formatting: bool = True,
    create_if_missing: bool = True
) -> bool:
    """
    Update frontmatter fields in an existing markdown file.

    Preserves original YAML formatting, indentation, quotes, and field order
    when preserve_formatting=True.

    Args:
        file_path: Path to markdown file
        updates: Dict of frontmatter fields to update/add
        preserve_formatting: If True, use ruamel.yaml to preserve formatting.
                           If False, use standard yaml library (faster but reformats)
        create_if_missing: Create frontmatter block if it doesn't exist

    Returns:
        True if successful, False otherwise

    Example:
        update_frontmatter(
            "note.md",
            {"status": "active", "updated": "2024-01-15"},
            preserve_formatting=True
        )
    """
    file_path = Path(file_path)

    try:
        content = file_path.read_text(encoding="utf-8")

        if content.startswith('---'):
            # Find end of frontmatter block
            end_idx = content.find('\n---\n', 3)
            if end_idx == -1:
                logger.warning(f"Malformed frontmatter in {file_path}")
                return False

            # Extract YAML between '---\n' and '\n---\n'
            frontmatter_yaml = content[4:end_idx]
            # Keep everything after '\n---' (including the \n after ---)
            remaining_content = content[end_idx + 4:]

            if preserve_formatting:
                # Use ruamel.yaml to preserve formatting
                ryaml = YAML()
                ryaml.preserve_quotes = True
                ryaml.default_flow_style = None
                ryaml.map_indent = 2
                ryaml.sequence_indent = 2
                ryaml.sequence_dash_offset = 0

                # Load existing frontmatter
                frontmatter = ryaml.load(frontmatter_yaml) or {}

                # Update fields
                for key, value in updates.items():
                    frontmatter[key] = value

                # Write back to string
                output = StringIO()
                ryaml.dump(frontmatter, output)
                updated_yaml = output.getvalue()

                # ruamel.yaml adds trailing newline, strip to avoid double newlines
                if updated_yaml.endswith('\n'):
                    updated_yaml = updated_yaml[:-1]
            else:
                # Use standard yaml library (faster but reformats)
                frontmatter = yaml.safe_load(frontmatter_yaml) or {}

                for key, value in updates.items():
                    frontmatter[key] = value

                updated_yaml = yaml.dump(
                    frontmatter,
                    default_flow_style=False,
                    allow_unicode=True,
                    sort_keys=False
                )
                if updated_yaml.endswith('\n'):
                    updated_yaml = updated_yaml[:-1]

            # Reconstruct: ---\n{yaml}\n---{remaining}
            # remaining_content starts with \n already
            new_content = f"---\n{updated_yaml}\n---{remaining_content}"

        else:
            # No existing frontmatter
            if not create_if_missing:
                logger.warning(f"No frontmatter in {file_path} and create_if_missing=False")
                return False

            # Create new frontmatter block
            yaml_str = yaml.dump(
                updates,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False
            )
            new_content = f"---\n{yaml_str}---\n\n{content}"

        file_path.write_text(new_content, encoding="utf-8")
        logger.info(f"Updated frontmatter in {file_path.name}: {list(updates.keys())}")
        return True

    except Exception as e:
        logger.error(f"Failed to update frontmatter in {file_path}: {e}")
        return False


def write_frontmatter(
    file_path: str | Path,
    frontmatter: Dict[str, Any],
    content: str,
    create_dirs: bool = True
) -> bool:
    """
    Write a new markdown file with frontmatter and content.

    Args:
        file_path: Path to markdown file to create
        frontmatter: Frontmatter metadata dict
        content: Markdown content (without frontmatter)
        create_dirs: Create parent directories if they don't exist

    Returns:
        True if successful, False otherwise

    Example:
        write_frontmatter(
            "notes/new-note.md",
            {"title": "My Note", "tags": ["work", "ideas"]},
            "# My Note\n\nContent here..."
        )
    """
    file_path = Path(file_path)

    try:
        if create_dirs:
            file_path.parent.mkdir(parents=True, exist_ok=True)

        yaml_str = yaml.dump(
            frontmatter,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False
        )
        full_content = f"---\n{yaml_str}---\n\n{content}"

        file_path.write_text(full_content, encoding="utf-8")
        logger.info(f"Wrote file with frontmatter: {file_path}")
        return True

    except Exception as e:
        logger.error(f"Failed to write file {file_path}: {e}")
        return False
