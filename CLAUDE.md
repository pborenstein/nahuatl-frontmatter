# CLAUDE.md - Repository Guide

This document provides a technical overview of the `nahuatl-frontmatter` library for AI assistants and developers working with this codebase.

## Purpose

**nahuatl-frontmatter** is a Python library for parsing and writing YAML frontmatter in Markdown files, specifically designed for Obsidian vault tools. It consolidates frontmatter operations across multiple projects (temoa, tagex, tequitl) with robust parsing and formatting preservation.

## Architecture Overview

The library is organized into three core modules:

```
src/nahuatl_frontmatter/
├── parser.py      # Reading frontmatter (python-frontmatter)
├── writer.py      # Writing frontmatter (ruamel.yaml)
└── obsidian.py    # Obsidian-specific utilities
```

### Design Philosophy

1. **Two-library approach**: Uses `python-frontmatter` for robust parsing and `ruamel.yaml` for format-preserving writes
2. **Defensive parsing**: Sanitizes YAML before parsing to handle common issues (unquoted colons, escape sequences)
3. **Format preservation**: Maintains user's original formatting (quotes, spacing, field order) when updating files
4. **Obsidian-first**: Built specifically for Obsidian's frontmatter conventions

## Module Breakdown

### 1. parser.py - Frontmatter Reading

**Key Functions:**
- `parse_file(file_path) -> (metadata_dict | None, content)`
- `parse_content(content_str) -> (metadata_dict | None, content)`

**Implementation Details:**

```python
# Parsing flow:
1. Read file content
2. _sanitize_frontmatter() - Quote values containing unquoted colons
3. suppress_stderr() - Hide C-level YAML errors
4. frontmatter.loads() - Parse using python-frontmatter
5. Return (metadata, content) tuple
```

**Error Handling:**
- Malformed YAML → Returns `(None, original_content)` 
- Missing file → Returns `(None, "")`
- Logs actionable error messages for escape sequence issues

**Sanitization Logic:**
```python
# _sanitize_frontmatter() handles:
# - Unquoted values with colons: url: https://example.com:8080
#   → Wraps in double quotes and escapes existing quotes
# - Preserves already-quoted values
# - Maintains YAML structure and formatting
```

### 2. writer.py - Frontmatter Writing

**Key Functions:**
- `update_frontmatter(file_path, updates, preserve_formatting=True, create_if_missing=True)`
- `write_frontmatter(file_path, frontmatter, content, create_dirs=True)`

**Implementation Details:**

```python
# Update flow (preserve_formatting=True):
1. Read file, extract frontmatter block between ---\n and \n---\n
2. Parse with ruamel.yaml (preserves quotes, spacing, order)
3. Update specified fields only
4. Dump back with ruamel.yaml
5. Reconstruct: ---\n{yaml}\n---{remaining_content}

# Fast mode (preserve_formatting=False):
- Uses standard yaml library (faster but reformats everything)
```

**Format Preservation:**
```python
ryaml = YAML()
ryaml.preserve_quotes = True        # Keep original quote style
ryaml.default_flow_style = None     # Maintain array style
ryaml.map_indent = 2
ryaml.sequence_indent = 2
```

**Edge Cases Handled:**
- No existing frontmatter → Creates new block if `create_if_missing=True`
- Malformed frontmatter → Logs warning, returns False
- Missing parent directories → Creates if `create_dirs=True`

### 3. obsidian.py - Obsidian Utilities

**Key Functions:**
- `extract_tags(metadata) -> List[str]`
- `normalize_type(metadata) -> List[str]`

**Tag Extraction Logic:**

Handles all Obsidian tag formats:
```yaml
# Array format
tags: [work, notes, ideas]

# Comma-separated string
tags: "work, notes, ideas"

# Single string
tags: single-tag

# Singular field
tag: work

# Combined (both tags and tag fields)
tags: [work, notes]
tag: ideas
# → ["work", "notes", "ideas"]
```

**Type Normalization Logic:**

```yaml
# Single string
type: gleaning  # → ["gleaning"]

# Inline array
type: [gleaning, note]  # → ["gleaning", "note"]

# YAML array
type:
  - writing
  - article  # → ["writing", "article"]

# Null or missing
type: null  # → []
```

## Testing Structure

```
tests/
├── test_parser.py    # Parse edge cases, sanitization
├── test_writer.py    # Update/write operations, formatting
└── test_obsidian.py  # Tag/type extraction variants
```

**Test Coverage Areas:**
- Frontmatter parsing with various YAML formats
- Sanitization of problematic YAML (colons, escape sequences)
- Format preservation during updates
- Tag extraction from multiple formats
- Type field normalization
- Error handling (malformed YAML, missing files)

## Utility Scripts

### scripts/find_yaml_issues.py

Scans a vault for files with YAML escape sequence errors.

```bash
python scripts/find_yaml_issues.py /path/to/vault
```

**What it finds:**
- Invalid escape sequences in frontmatter (e.g., `\u`, `\x` without proper hex)
- Files that fail to parse with python-frontmatter

**Use case:** Identify problematic files before bulk processing

### scripts/fix_yaml_escapes.py

(Likely) Fixes YAML escape issues by quoting or escaping values.

## Dependencies

```toml
# Core dependencies
python-frontmatter>=1.0.0  # Battle-tested frontmatter parser
ruamel.yaml>=0.17.0        # Format-preserving YAML library

# Dev dependencies
pytest>=7.0.0              # Testing framework
pytest-cov>=4.0.0          # Coverage reporting
```

**Why not obsidiantools?**
- Read-only (no write support)
- Last updated Jan 2023 (potentially stale)
- Includes unnecessary features (graph analysis, canvas)
- This library is focused and actively maintained

## Common Usage Patterns

### 1. Parse vault file frontmatter

```python
from nahuatl_frontmatter import parse_file, extract_tags

metadata, content = parse_file("vault/note.md")
if metadata:
    tags = extract_tags(metadata)
    note_type = metadata.get("type", "")
```

### 2. Bulk update frontmatter fields

```python
from pathlib import Path
from nahuatl_frontmatter import update_frontmatter

vault = Path("vault")
for md_file in vault.rglob("*.md"):
    update_frontmatter(
        md_file,
        {"last_processed": "2024-01-15"},
        preserve_formatting=True  # Keep user's formatting
    )
```

### 3. Create new note with frontmatter

```python
from nahuatl_frontmatter import write_frontmatter

write_frontmatter(
    "vault/new-note.md",
    {"title": "New Note", "tags": ["work"], "created": "2024-01-15"},
    "# New Note\n\nContent here..."
)
```

## Error Handling Strategy

The library uses defensive parsing with graceful degradation:

1. **Sanitization first**: Fix common issues before parsing
2. **Suppress noisy errors**: Hide C-level YAML warnings
3. **Fallback to content**: Return full file as content if parse fails
4. **Actionable logging**: Provide specific guidance for fixable issues

Example:
```python
# If YAML escape error detected:
logger.debug(
    "YAML escape sequence error in note.md\n"
    "Fix: Use single quotes (') instead of double quotes (\")"
)
```

## Integration with Other Projects

This library serves as the frontmatter foundation for:

- **temoa**: Local semantic search for Obsidian vaults
  - Uses `parse_file()` to extract metadata for indexing
  - Uses `extract_tags()` for tag-based filtering

- **tagex**: Tag extraction and analysis
  - Uses `extract_tags()` to collect all vault tags
  - Uses `normalize_type()` for type-based categorization

- **tequitl**: (Future project using this library)

## Development Workflow

```bash
# Setup environment
uv sync

# Run tests
uv run pytest tests/ -v

# Run with coverage
uv run pytest tests/ --cov=src/nahuatl_frontmatter

# Install for development in another project
cd ../other-project
uv add ../nahuatl-frontmatter  # Local path
```

## Key Design Decisions

### Why sanitize before parsing?

Rather than failing on malformed YAML, the library attempts to fix common issues:
- Unquoted URLs with colons
- Missing quotes around special characters
This makes it more resilient to real-world Obsidian vaults with varying YAML quality.

### Why suppress stderr?

The underlying C-level YAML parser (from python-frontmatter) writes errors directly to stderr, which pollutes output. The `suppress_stderr()` context manager redirects at the file descriptor level to hide these messages while still capturing Python exceptions.

### Why two YAML libraries?

- **python-frontmatter** uses PyYAML internally, which is fast and robust but loses formatting
- **ruamel.yaml** preserves formatting but is slower and more complex
- Best of both: Read with frontmatter, write with ruamel.yaml when formatting matters

### Why return (None, content) on error?

Allows downstream code to process the file content even if frontmatter parsing fails, rather than crashing the entire pipeline.

## Future Considerations

Potential enhancements:
- Async file I/O for bulk operations
- Caching parsed frontmatter to avoid re-parsing
- Schema validation (e.g., required fields, type checking)
- Automatic backup before write operations
- Support for TOML/JSON frontmatter (currently YAML only)

## Version History

- **0.1.0**: Initial release
  - Core parsing and writing functionality
  - Obsidian tag/type utilities
  - Comprehensive test suite

## Quick Reference

```python
# Import everything
from nahuatl_frontmatter import (
    parse_file, parse_content,           # Reading
    update_frontmatter, write_frontmatter, # Writing
    extract_tags, normalize_type          # Obsidian utils
)

# Parse
metadata, content = parse_file("note.md")

# Update (preserves formatting)
update_frontmatter("note.md", {"status": "done"})

# Write new
write_frontmatter("new.md", {"title": "Hi"}, "Content")

# Extract tags (handles all formats)
tags = extract_tags(metadata)

# Normalize type field
types = normalize_type(metadata)
```

---

**Last Updated**: 2024-12-20  
**Python Version**: >=3.10  
**License**: MIT
