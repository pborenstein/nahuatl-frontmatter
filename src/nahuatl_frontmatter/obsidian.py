"""Obsidian-specific frontmatter utilities."""

from typing import List, Dict, Any, Optional


def extract_tags(metadata: Optional[Dict[str, Any]]) -> List[str]:
    """
    Extract tags from frontmatter metadata.

    Handles multiple tag formats:

    - tags: [tag1, tag2, tag3]     → ["tag1", "tag2", "tag3"]
    - tags: "tag1, tag2, tag3"     → ["tag1", "tag2", "tag3"]
    - tags: single-tag             → ["single-tag"]
    - tag: work                    → ["work"]
    - Both 'tags' and 'tag' fields → combined list

    Args:
        metadata: Parsed frontmatter metadata dict (or None)

    Returns:
        List of tag strings (empty if no tags or metadata is None)

    Example:
        metadata = {"tags": ["work", "notes"], "tag": "ideas"}
        tags = extract_tags(metadata)  # ["work", "notes", "ideas"]
    """
    if not metadata:
        return []

    tags = []

    # Check both 'tags' and 'tag' fields (some users use singular)
    for field in ['tags', 'tag']:
        if field in metadata:
            tag_value = metadata[field]
            tags.extend(_parse_tag_value(tag_value))

    return tags


def _parse_tag_value(tag_value: Any) -> List[str]:
    """
    Parse tag value from frontmatter into list of strings.

    Handles:
    - None → []
    - list → [str(tag) for tag in list]
    - string with commas → split on comma
    - single string → [string]
    - other types → [str(value)]

    Args:
        tag_value: Value from frontmatter (can be string, list, None, or other types)

    Returns:
        List of tag strings
    """
    if tag_value is None:
        return []

    if isinstance(tag_value, list):
        # Handle array format: tags: [tag1, tag2, tag3]
        return [str(tag).strip() for tag in tag_value if tag]

    if isinstance(tag_value, str):
        # Handle string format: tags: "tag1, tag2, tag3"
        if ',' in tag_value:
            return [tag.strip() for tag in tag_value.split(',') if tag.strip()]
        else:
            # Single tag: tags: single-tag
            return [tag_value.strip()] if tag_value.strip() else []

    # Handle other types by converting to string
    return [str(tag_value).strip()] if str(tag_value).strip() else []


def normalize_type(metadata: Optional[Dict[str, Any]]) -> List[str]:
    """
    Extract and normalize type field from frontmatter.

    Handles multiple YAML formats:

    - type: gleaning               → ["gleaning"]
    - type: [gleaning, note]       → ["gleaning", "note"]
    - type:                        → ["writing", "article"]
        - writing
        - article
    - type: null                   → []
    - (no type field)              → []

    Args:
        metadata: Parsed frontmatter metadata dict (or None)

    Returns:
        List of type strings (empty if no type or metadata is None)

    Example:
        metadata = {"type": ["gleaning", "note"]}
        types = normalize_type(metadata)  # ["gleaning", "note"]
    """
    if not metadata:
        return []

    type_value = metadata.get("type")

    if type_value is None:
        return []

    if isinstance(type_value, str):
        return [type_value.strip()]

    if isinstance(type_value, list):
        return [str(t).strip() for t in type_value if t]

    return []
