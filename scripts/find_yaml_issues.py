#!/usr/bin/env python3
"""
Find markdown files with YAML frontmatter escape sequence issues.

Usage:
    python scripts/find_yaml_issues.py /path/to/vault
"""

import sys
from pathlib import Path
import frontmatter


def check_file(file_path: Path) -> tuple[bool, str]:
    """
    Check if file has YAML escape issues.

    Returns:
        (has_error, error_message)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            frontmatter.load(f)
        return False, ""
    except Exception as e:
        error_msg = str(e)
        if 'escape' in error_msg.lower() or 'unicode' in error_msg.lower():
            return True, error_msg
        return False, ""


def scan_vault(vault_path: Path):
    """Scan vault for YAML escape issues."""
    issues = []

    for md_file in vault_path.rglob("*.md"):
        # Skip hidden directories
        if any(part.startswith('.') for part in md_file.parts):
            continue

        has_error, error_msg = check_file(md_file)
        if has_error:
            issues.append((md_file, error_msg))

    return issues


def main():
    if len(sys.argv) < 2:
        print("Usage: python find_yaml_issues.py /path/to/vault")
        sys.exit(1)

    vault_path = Path(sys.argv[1])
    if not vault_path.exists():
        print(f"Error: {vault_path} does not exist")
        sys.exit(1)

    print(f"Scanning {vault_path} for YAML escape issues...")
    issues = scan_vault(vault_path)

    if not issues:
        print("✓ No YAML escape issues found!")
        return

    print(f"\n✗ Found {len(issues)} files with YAML escape issues:\n")

    for file_path, error in issues:
        rel_path = file_path.relative_to(vault_path)
        print(f"  {rel_path}")
        # Extract just the relevant part of the error
        if "line" in error:
            lines = error.split('\n')
            relevant = [l for l in lines if 'line' in l or 'column' in l]
            if relevant:
                print(f"    → {relevant[0].strip()}")
        print()

    print("\nHow to fix:")
    print("  1. Use single quotes (') instead of double quotes (\") for values with backslashes")
    print("  2. OR escape backslashes by doubling them: \\\\ instead of \\")
    print("\nExample fixes:")
    print('  Before: url: "https://example.com\\user"')
    print("  After:  url: 'https://example.com\\user'")
    print('  OR:     url: "https://example.com\\\\user"')


if __name__ == "__main__":
    main()
