"""Tests for frontmatter parsing."""

import pytest
from pathlib import Path
from nahuatl_frontmatter import parse_file, parse_content


def test_parse_content_with_frontmatter():
    """Test parsing markdown content with frontmatter."""
    content = """---
title: Test Note
tags: [test, example]
---

# Test Note

This is the content.
"""
    metadata, body = parse_content(content)

    assert metadata is not None
    assert metadata["title"] == "Test Note"
    assert metadata["tags"] == ["test", "example"]
    assert "# Test Note" in body
    assert "This is the content" in body


def test_parse_content_without_frontmatter():
    """Test parsing markdown without frontmatter."""
    content = "# Just a note\n\nNo frontmatter here."

    metadata, body = parse_content(content)

    assert metadata is None or metadata == {}
    assert "# Just a note" in body


def test_parse_content_empty_frontmatter():
    """Test parsing with empty frontmatter block."""
    content = """---
---

# Empty frontmatter
"""
    metadata, body = parse_content(content)

    # python-frontmatter returns empty dict for empty frontmatter
    assert metadata == {} or metadata is None
    assert "# Empty frontmatter" in body


def test_parse_content_multiline_values():
    """Test parsing frontmatter with multiline values."""
    content = """---
title: Test
description: |
  This is a long
  multiline description
  that spans several lines.
tags: [one, two]
---

Content here.
"""
    metadata, body = parse_content(content)

    assert metadata is not None
    assert metadata["title"] == "Test"
    assert "multiline description" in metadata["description"]
    assert metadata["tags"] == ["one", "two"]


def test_parse_content_yaml_array():
    """Test parsing YAML array format."""
    content = """---
tags:
  - work
  - notes
  - ideas
type: project
---

Content.
"""
    metadata, body = parse_content(content)

    assert metadata is not None
    assert metadata["tags"] == ["work", "notes", "ideas"]
    assert metadata["type"] == "project"


def test_parse_content_special_characters():
    """Test parsing frontmatter with special characters."""
    content = """---
title: "Note: Special & Characters"
url: "https://example.com/path?query=value"
---

Content.
"""
    metadata, body = parse_content(content)

    assert metadata is not None
    assert "Special & Characters" in metadata["title"]
    assert "https://example.com" in metadata["url"]


def test_parse_file(tmp_path):
    """Test parsing frontmatter from a file."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: File Test
status: active
---

# File Test
""")

    metadata, body = parse_file(file_path)

    assert metadata is not None
    assert metadata["title"] == "File Test"
    assert metadata["status"] == "active"
    assert "# File Test" in body


def test_parse_file_nonexistent(tmp_path):
    """Test parsing nonexistent file returns None."""
    file_path = tmp_path / "nonexistent.md"

    metadata, body = parse_file(file_path)

    assert metadata is None
    assert body == ""


def test_parse_content_malformed_yaml():
    """Test parsing malformed YAML gracefully degrades."""
    content = """---
title: Test
tags: [unclosed array
---

Content.
"""
    metadata, body = parse_content(content)

    # Should return None for metadata on parse error
    # python-frontmatter handles this gracefully
    # Body should still be returned
    assert isinstance(body, str)


def test_parse_content_nested_structures():
    """Test parsing nested YAML structures."""
    content = """---
metadata:
  created: 2024-01-15
  author: test
tags: [nested, test]
---

Content.
"""
    metadata, body = parse_content(content)

    assert metadata is not None
    assert "metadata" in metadata
    # PyYAML automatically converts dates to date objects
    assert str(metadata["metadata"]["created"]) == "2024-01-15"
    assert metadata["metadata"]["author"] == "test"


def test_parse_content_with_replaced_stderr(monkeypatch):
    """sys.stderr without a file descriptor (CliRunner, capture) must not drop frontmatter."""
    import io
    monkeypatch.setattr("sys.stderr", io.StringIO())
    metadata, body = parse_content("---\ntype: gleaning\n---\n\nBody\n")
    assert metadata == {"type": "gleaning"}
    assert body.strip() == "Body"
