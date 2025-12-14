#!/usr/bin/env python3
"""
Fix YAML frontmatter escape sequence issues by converting double quotes to single quotes.

Usage:
    python scripts/fix_yaml_escapes.py /path/to/vault [--dry-run]
"""

import sys
import re
from pathlib import Path
import frontmatter


def has_yaml_error(file_path: Path) -> bool:
    """Check if file has YAML escape issues."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            frontmatter.load(f)
        return False
    except Exception as e:
        error_msg = str(e).lower()
        return 'escape' in error_msg or 'unicode' in error_msg


def fix_file(file_path: Path, dry_run: bool = False) -> bool:
    """
    Fix YAML escape issues in a file by converting double quotes to single quotes.

    Returns:
        True if file was modified
    """
    content = file_path.read_text(encoding='utf-8')

    # Extract frontmatter
    if not content.startswith('---'):
        return False

    end_idx = content.find('\n---\n', 3)
    if end_idx == -1:
        return False

    frontmatter_block = content[4:end_idx]
    body = content[end_idx + 5:]

    # Fix: Convert double quotes to single quotes in frontmatter
    # This prevents backslashes from being interpreted as escape sequences
    fixed_frontmatter = frontmatter_block.replace('"', "'")

    # Reconstruct file
    fixed_content = f"---\n{fixed_frontmatter}\n---\n{body}"

    if dry_run:
        print(f"  Would fix: {file_path}")
        return True

    # Verify the fix works before writing
    try:
        import yaml
        yaml.safe_load(fixed_frontmatter)
    except Exception as e:
        print(f"  ✗ Fix failed for {file_path}: {e}")
        return False

    # Write fixed content
    file_path.write_text(fixed_content, encoding='utf-8')
    print(f"  ✓ Fixed: {file_path}")
    return True


def scan_and_fix(vault_path: Path, dry_run: bool = False):
    """Scan vault and fix YAML escape issues."""
    fixed_count = 0
    error_count = 0

    for md_file in vault_path.rglob("*.md"):
        # Skip hidden directories
        if any(part.startswith('.') for part in md_file.parts):
            continue

        if has_yaml_error(md_file):
            try:
                if fix_file(md_file, dry_run):
                    fixed_count += 1
            except Exception as e:
                print(f"  ✗ Error fixing {md_file}: {e}")
                error_count += 1

    return fixed_count, error_count


def main():
    if len(sys.argv) < 2:
        print("Usage: python fix_yaml_escapes.py /path/to/vault [--dry-run]")
        sys.exit(1)

    vault_path = Path(sys.argv[1])
    if not vault_path.exists():
        print(f"Error: {vault_path} does not exist")
        sys.exit(1)

    dry_run = "--dry-run" in sys.argv

    if dry_run:
        print(f"DRY RUN: Scanning {vault_path} (no files will be modified)\n")
    else:
        print(f"Scanning and fixing {vault_path}...\n")

    fixed, errors = scan_and_fix(vault_path, dry_run)

    print(f"\n{'Would fix' if dry_run else 'Fixed'}: {fixed} files")
    if errors:
        print(f"Errors: {errors} files")

    if dry_run and fixed > 0:
        print("\nRun without --dry-run to apply fixes")


if __name__ == "__main__":
    main()
