"""Tests for frontmatter writing."""

import pytest
from pathlib import Path
from nahuatl_frontmatter import update_frontmatter, write_frontmatter, parse_file


def test_update_frontmatter_existing(tmp_path):
    """Test updating existing frontmatter fields."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: Original Title
status: draft
created: 2024-01-01
---

# Original content
""")

    success = update_frontmatter(
        file_path,
        {"status": "active", "updated": "2024-01-15"}
    )

    assert success is True

    metadata, body = parse_file(file_path)
    assert metadata["title"] == "Original Title"  # Preserved
    assert metadata["status"] == "active"  # Updated
    # PyYAML converts dates to date objects
    assert str(metadata["created"]) == "2024-01-01"  # Preserved
    assert metadata["updated"] == "2024-01-15"  # Added
    assert "# Original content" in body


def test_update_frontmatter_preserve_formatting(tmp_path):
    """Test that updating preserves original formatting."""
    file_path = tmp_path / "test.md"
    original = """---
title: "Quoted Title"
tags:
  - work
  - notes
status: draft
---

Content.
"""
    file_path.write_text(original)

    success = update_frontmatter(
        file_path,
        {"status": "active"},
        preserve_formatting=True
    )

    assert success is True

    # Read raw content to check formatting preservation
    updated = file_path.read_text()

    # Should still have YAML array format for tags (list items with dashes)
    # ruamel.yaml may adjust indentation but preserves list structure
    assert "- work" in updated
    assert "- notes" in updated
    # Quotes should be preserved
    assert '"Quoted Title"' in updated


def test_update_frontmatter_no_preserve_formatting(tmp_path):
    """Test updating without formatting preservation."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: Test
tags:
  - work
status: draft
---

Content.
""")

    success = update_frontmatter(
        file_path,
        {"status": "active"},
        preserve_formatting=False
    )

    assert success is True

    metadata, _ = parse_file(file_path)
    assert metadata["status"] == "active"
    # Formatting may change but content is correct


def test_update_frontmatter_create_if_missing(tmp_path):
    """Test creating frontmatter if it doesn't exist."""
    file_path = tmp_path / "test.md"
    file_path.write_text("# Just content\n\nNo frontmatter.")

    success = update_frontmatter(
        file_path,
        {"title": "New Note", "tags": ["test"]},
        create_if_missing=True
    )

    assert success is True

    metadata, body = parse_file(file_path)
    assert metadata["title"] == "New Note"
    assert metadata["tags"] == ["test"]
    assert "# Just content" in body


def test_update_frontmatter_no_create(tmp_path):
    """Test not creating frontmatter when create_if_missing=False."""
    file_path = tmp_path / "test.md"
    file_path.write_text("# Just content")

    success = update_frontmatter(
        file_path,
        {"title": "New Note"},
        create_if_missing=False
    )

    assert success is False  # Should fail

    # Content should be unchanged
    content = file_path.read_text()
    assert content == "# Just content"


def test_update_frontmatter_malformed(tmp_path):
    """Test handling malformed frontmatter."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: Test
tags: [unclosed
---

Content.
""")

    success = update_frontmatter(
        file_path,
        {"status": "active"}
    )

    # Should fail gracefully
    assert success is False


def test_write_frontmatter_new_file(tmp_path):
    """Test writing a new file with frontmatter."""
    file_path = tmp_path / "new-note.md"

    success = write_frontmatter(
        file_path,
        {"title": "New Note", "tags": ["work", "ideas"]},
        "# New Note\n\nContent here.",
        create_dirs=True
    )

    assert success is True
    assert file_path.exists()

    metadata, body = parse_file(file_path)
    assert metadata["title"] == "New Note"
    assert metadata["tags"] == ["work", "ideas"]
    assert "# New Note" in body
    assert "Content here" in body


def test_write_frontmatter_create_dirs(tmp_path):
    """Test creating parent directories."""
    file_path = tmp_path / "subdir" / "nested" / "note.md"

    success = write_frontmatter(
        file_path,
        {"title": "Nested Note"},
        "Content.",
        create_dirs=True
    )

    assert success is True
    assert file_path.exists()
    assert file_path.parent.exists()


def test_write_frontmatter_no_create_dirs(tmp_path):
    """Test not creating parent directories when create_dirs=False."""
    file_path = tmp_path / "nonexistent" / "note.md"

    success = write_frontmatter(
        file_path,
        {"title": "Test"},
        "Content.",
        create_dirs=False
    )

    assert success is False
    assert not file_path.exists()


def test_update_frontmatter_unicode(tmp_path):
    """Test handling unicode characters in frontmatter."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: Test
---

Content.
""", encoding="utf-8")

    success = update_frontmatter(
        file_path,
        {"description": "Testing: 日本語, émojis 🎉, and symbols ⚡"}
    )

    assert success is True

    metadata, _ = parse_file(file_path)
    assert "日本語" in metadata["description"]
    assert "🎉" in metadata["description"]


def test_update_frontmatter_preserve_field_order(tmp_path):
    """Test that field order is preserved when possible."""
    file_path = tmp_path / "test.md"
    file_path.write_text("""---
title: First
status: Second
tags: Third
---

Content.
""")

    success = update_frontmatter(
        file_path,
        {"status": "updated"},
        preserve_formatting=True
    )

    assert success is True

    # Check that title still comes before status
    content = file_path.read_text()
    title_pos = content.find("title:")
    status_pos = content.find("status:")
    assert title_pos < status_pos
