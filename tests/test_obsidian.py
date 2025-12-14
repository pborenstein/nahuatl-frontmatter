"""Tests for Obsidian-specific utilities."""

import pytest
from nahuatl_frontmatter.obsidian import extract_tags, normalize_type


# Tag extraction tests

def test_extract_tags_array_format():
    """Test extracting tags from array format."""
    metadata = {"tags": ["work", "notes", "ideas"]}
    tags = extract_tags(metadata)
    assert tags == ["work", "notes", "ideas"]


def test_extract_tags_comma_separated():
    """Test extracting tags from comma-separated string."""
    metadata = {"tags": "work, notes, ideas"}
    tags = extract_tags(metadata)
    assert tags == ["work", "notes", "ideas"]


def test_extract_tags_single_string():
    """Test extracting single tag string."""
    metadata = {"tags": "work"}
    tags = extract_tags(metadata)
    assert tags == ["work"]


def test_extract_tags_singular_field():
    """Test extracting from 'tag' field (singular)."""
    metadata = {"tag": "work"}
    tags = extract_tags(metadata)
    assert tags == ["work"]


def test_extract_tags_both_fields():
    """Test extracting from both 'tags' and 'tag' fields."""
    metadata = {"tags": ["work", "notes"], "tag": "ideas"}
    tags = extract_tags(metadata)
    assert "work" in tags
    assert "notes" in tags
    assert "ideas" in tags
    assert len(tags) == 3


def test_extract_tags_none():
    """Test extracting tags from None metadata."""
    tags = extract_tags(None)
    assert tags == []


def test_extract_tags_empty_dict():
    """Test extracting tags from empty dict."""
    tags = extract_tags({})
    assert tags == []


def test_extract_tags_no_tag_field():
    """Test extracting tags when no tag field exists."""
    metadata = {"title": "Test", "status": "active"}
    tags = extract_tags(metadata)
    assert tags == []


def test_extract_tags_null_value():
    """Test extracting tags when value is null."""
    metadata = {"tags": None}
    tags = extract_tags(metadata)
    assert tags == []


def test_extract_tags_empty_array():
    """Test extracting tags from empty array."""
    metadata = {"tags": []}
    tags = extract_tags(metadata)
    assert tags == []


def test_extract_tags_empty_string():
    """Test extracting tags from empty string."""
    metadata = {"tags": ""}
    tags = extract_tags(metadata)
    assert tags == []


def test_extract_tags_whitespace():
    """Test extracting tags handles whitespace."""
    metadata = {"tags": "  work  , notes ,  ideas  "}
    tags = extract_tags(metadata)
    assert tags == ["work", "notes", "ideas"]


def test_extract_tags_mixed_types():
    """Test extracting tags from mixed types (numbers, etc)."""
    metadata = {"tags": [123, "work", None, "notes"]}
    tags = extract_tags(metadata)
    assert "123" in tags
    assert "work" in tags
    assert "notes" in tags


def test_extract_tags_number_value():
    """Test extracting tags when value is a number."""
    metadata = {"tag": 42}
    tags = extract_tags(metadata)
    assert tags == ["42"]


# Type normalization tests

def test_normalize_type_string():
    """Test normalizing single string type."""
    metadata = {"type": "gleaning"}
    types = normalize_type(metadata)
    assert types == ["gleaning"]


def test_normalize_type_array():
    """Test normalizing array type."""
    metadata = {"type": ["gleaning", "note"]}
    types = normalize_type(metadata)
    assert types == ["gleaning", "note"]


def test_normalize_type_yaml_array():
    """Test normalizing YAML array format."""
    # This is how it appears after YAML parsing
    metadata = {"type": ["writing", "article"]}
    types = normalize_type(metadata)
    assert types == ["writing", "article"]


def test_normalize_type_null():
    """Test normalizing null type."""
    metadata = {"type": None}
    types = normalize_type(metadata)
    assert types == []


def test_normalize_type_missing():
    """Test normalizing when type field is missing."""
    metadata = {"title": "Test"}
    types = normalize_type(metadata)
    assert types == []


def test_normalize_type_none_metadata():
    """Test normalizing with None metadata."""
    types = normalize_type(None)
    assert types == []


def test_normalize_type_empty_dict():
    """Test normalizing with empty dict."""
    types = normalize_type({})
    assert types == []


def test_normalize_type_empty_array():
    """Test normalizing empty array."""
    metadata = {"type": []}
    types = normalize_type(metadata)
    assert types == []


def test_normalize_type_whitespace():
    """Test normalizing handles whitespace."""
    metadata = {"type": "  gleaning  "}
    types = normalize_type(metadata)
    assert types == ["gleaning"]


def test_normalize_type_array_with_whitespace():
    """Test normalizing array with whitespace."""
    metadata = {"type": ["  gleaning  ", "  note  "]}
    types = normalize_type(metadata)
    assert types == ["gleaning", "note"]


def test_normalize_type_array_with_none():
    """Test normalizing array containing None values."""
    metadata = {"type": ["gleaning", None, "note"]}
    types = normalize_type(metadata)
    assert types == ["gleaning", "note"]
    assert len(types) == 2


def test_normalize_type_mixed_types():
    """Test normalizing array with mixed types."""
    metadata = {"type": ["gleaning", 123, "note"]}
    types = normalize_type(metadata)
    assert "gleaning" in types
    assert "123" in types
    assert "note" in types


# Integration tests

def test_extract_tags_and_normalize_type_together():
    """Test using both utilities on same metadata."""
    metadata = {
        "title": "Test Note",
        "tags": ["work", "notes"],
        "type": ["gleaning", "reference"]
    }

    tags = extract_tags(metadata)
    types = normalize_type(metadata)

    assert tags == ["work", "notes"]
    assert types == ["gleaning", "reference"]


def test_real_world_obsidian_frontmatter():
    """Test with realistic Obsidian frontmatter."""
    metadata = {
        "title": "Project Planning",
        "tags": ["projects", "planning", "2024"],
        "type": "project",
        "status": "active",
        "created": "2024-01-15",
        "priority": "high"
    }

    tags = extract_tags(metadata)
    types = normalize_type(metadata)

    assert tags == ["projects", "planning", "2024"]
    assert types == ["project"]
