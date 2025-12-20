# nahuatl-frontmatter

Shared frontmatter parsing library for Obsidian vault tools.

## Features

- **Robust parsing** - Uses `python-frontmatter` for reliable YAML/JSON/TOML frontmatter parsing
- **Formatting preservation** - Uses `ruamel.yaml` to maintain user's original formatting when updating
- **Obsidian-specific utilities** - Tag extraction and type normalization for Obsidian vaults
- **Well-tested** - Comprehensive test suite covering edge cases
- **Simple API** - Clean, intuitive interface for reading and writing frontmatter

## Installation

This package is distributed as a Git repository. Install it directly from GitHub:

```bash
# Install with uv (recommended)
uv add git+https://github.com/yourusername/nahuatl-frontmatter.git

# Or install a specific version/tag
uv add git+https://github.com/yourusername/nahuatl-frontmatter.git@v0.1.0

# Or with pip
pip install git+https://github.com/yourusername/nahuatl-frontmatter.git
```

**Note:** Replace `yourusername` with your actual GitHub username once the repository is pushed.

## Quick Start

### Reading Frontmatter

```python
from nahuatl_frontmatter import parse_file, parse_content

# Parse from file
metadata, content = parse_file("note.md")
if metadata:
    title = metadata.get("title", "")
    tags = metadata.get("tags", [])

# Parse from string
markdown = """---
title: My Note
tags: [work, ideas]
---

# Content here
"""
metadata, content = parse_content(markdown)
```

### Writing/Updating Frontmatter

```python
from nahuatl_frontmatter import update_frontmatter, write_frontmatter

# Update existing frontmatter (preserves formatting)
update_frontmatter(
    "note.md",
    {"status": "active", "updated": "2024-01-15"},
    preserve_formatting=True
)

# Write new file with frontmatter
write_frontmatter(
    "new-note.md",
    {"title": "New Note", "tags": ["work"]},
    "# New Note\n\nContent here."
)
```

### Obsidian Utilities

```python
from nahuatl_frontmatter import extract_tags, normalize_type

metadata = {
    "tags": ["work", "notes"],
    "tag": "ideas",  # Also supports singular 'tag' field
    "type": ["gleaning", "reference"]
}

# Extract tags (handles arrays, comma-separated, etc.)
tags = extract_tags(metadata)
# ["work", "notes", "ideas"]

# Normalize type field (handles string, array, null)
types = normalize_type(metadata)
# ["gleaning", "reference"]
```

## API Reference

### Parsing

**`parse_file(file_path: str | Path) -> Tuple[Optional[Dict], str]`**

Parse frontmatter from a markdown file.

- Returns `(metadata_dict, content_without_frontmatter)`
- Returns `(None, content)` if no frontmatter or parse error

**`parse_content(content: str) -> Tuple[Optional[Dict], str]`**

Parse frontmatter from markdown content string.

- Returns `(metadata_dict, content_without_frontmatter)`
- Returns `(None, content)` if no frontmatter or parse error

### Writing

**`update_frontmatter(file_path, updates, preserve_formatting=True, create_if_missing=True) -> bool`**

Update frontmatter fields in an existing file.

- `preserve_formatting` - Use ruamel.yaml to preserve formatting (slower but safer)
- `create_if_missing` - Create frontmatter block if it doesn't exist
- Returns `True` if successful, `False` otherwise

**`write_frontmatter(file_path, frontmatter, content, create_dirs=True) -> bool`**

Write a new markdown file with frontmatter.

- `create_dirs` - Create parent directories if needed
- Returns `True` if successful, `False` otherwise

### Obsidian Utilities

**`extract_tags(metadata: Optional[Dict]) -> List[str]`**

Extract tags from frontmatter metadata.

Handles multiple formats:

- `tags: [tag1, tag2]` - array format
- `tags: "tag1, tag2"` - comma-separated
- `tags: single-tag` - single string
- `tag: work` - singular field
- Both `tags` and `tag` fields combined

**`normalize_type(metadata: Optional[Dict]) -> List[str]`**

Extract and normalize type field from frontmatter.

Handles multiple formats:

- `type: gleaning` - single string
- `type: [gleaning, note]` - inline array
- YAML array format
- `type: null` or missing - returns `[]`

## Design Philosophy

### Why This Library?

This library consolidates frontmatter parsing across multiple Obsidian vault tools (temoa, tagex, tequitl). It addresses several common pain points:

1. **Inconsistent parsing** - Projects were using different approaches (custom regex, PyYAML, python-frontmatter)
2. **Formatting loss** - Standard YAML libraries reformat files, losing user's original style
3. **Repeated code** - Tag and type extraction logic duplicated across projects

### Why python-frontmatter + ruamel.yaml?

- **python-frontmatter** - Robust, battle-tested library for parsing frontmatter
- **ruamel.yaml** - Preserves formatting when writing (quotes, spacing, field order)
- **Best of both worlds** - Reliability for reading, preservation for writing

### Why Not obsidiantools?

While `obsidiantools` provides frontmatter parsing, it:

- Is read-only (no writing support)
- Was last updated January 2023
- Includes features we don't need (graph analysis, canvas, etc.)

This library is lightweight and focused on frontmatter operations.

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/nahuatl-frontmatter.git
cd nahuatl-frontmatter

# Install dependencies
uv sync

# Run tests
uv run pytest tests/

# Install for local development
uv pip install -e .
```

### Publishing Updates

When you make changes and want to use the new version in other projects:

```bash
# 1. Commit your changes
git add .
git commit -m "Description of changes"

# 2. Tag a new version
git tag v0.1.1
git push origin main --tags

# 3. Update in other projects
cd ../your-other-project
uv add git+https://github.com/yourusername/nahuatl-frontmatter.git@v0.1.1
```

Or install the latest development version without tagging:

```bash
# Install latest from main branch
uv add git+https://github.com/yourusername/nahuatl-frontmatter.git@main
```

## Testing

The library has comprehensive test coverage:

- `tests/test_parser.py` - Parsing edge cases
- `tests/test_writer.py` - Writing and updating tests
- `tests/test_obsidian.py` - Obsidian-specific utilities

Run tests with:

```bash
uv run pytest tests/ -v
```

## License

MIT License

## Projects Using This Library

- **temoa** - Local semantic search for Obsidian vaults
- **tagex** - Tag extraction and analysis for Obsidian

## Contributing

This library serves specific projects but contributions are welcome. Please ensure:

1. Tests pass
2. New features have tests
3. API remains simple and focused

