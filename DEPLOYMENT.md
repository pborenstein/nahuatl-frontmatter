# Deployment Guide - Git-Based Distribution

This guide walks you through setting up this package for Git-based distribution so you can use it in any project without path dependencies.

## Initial Setup (One-Time)

### Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `nahuatl-frontmatter`
3. Description: "Shared frontmatter parsing library for Obsidian vault tools"
4. Choose **Private** (or Public if you want to share)
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

### Step 2: Push to GitHub

```bash
cd /Users/philip/projects/nahuatl-projects/nahuatl-frontmatter

# Add the remote
git remote add origin https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git

# Push code
git branch -M main
git push -u origin main

# Push tags (if any)
git push --tags
```

### Step 3: Create Initial Release Tag

```bash
# Tag the current version
git tag v0.1.0 -m "Initial release"
git push origin v0.1.0
```

### Step 4: Update README with Correct URL

Replace `yourusername` in README.md with your actual GitHub username:

```bash
# Find and replace in README.md
sed -i '' 's/yourusername/YOUR_ACTUAL_USERNAME/g' README.md
git add README.md
git commit -m "Update GitHub username in README"
git push
```

## Using the Package

### In Any Project

Once pushed to GitHub, install from any project:

```bash
# Install latest version
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git

# Or install specific version
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git@v0.1.0

# Or install from main branch (latest development)
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git@main
```

### With pip

```bash
pip install git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git
```

### In pyproject.toml

You can also add it as a dependency in other projects:

```toml
[project]
dependencies = [
    "nahuatl-frontmatter @ git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git@v0.1.0",
]
```

## Publishing Updates

### Workflow for Changes

```bash
# 1. Make your changes
vim src/nahuatl_frontmatter/parser.py

# 2. Update version in pyproject.toml
# Change version = "0.1.0" to version = "0.1.1"

# 3. Run tests
uv run pytest tests/

# 4. Commit changes
git add .
git commit -m "Fix: description of what you changed"

# 5. Tag new version
git tag v0.1.1 -m "Bug fixes and improvements"

# 6. Push everything
git push origin main
git push origin v0.1.1
```

### Updating Projects That Use It

```bash
# In temoa or tagex or any other project:
cd /path/to/other-project

# Update to latest version
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git@v0.1.1

# Or force reinstall
uv remove nahuatl-frontmatter
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git@v0.1.1
```

## Version Management

### Semantic Versioning

Use semantic versioning: `MAJOR.MINOR.PATCH`

- **MAJOR**: Breaking changes (e.g., 1.0.0 → 2.0.0)
- **MINOR**: New features, backward compatible (e.g., 0.1.0 → 0.2.0)
- **PATCH**: Bug fixes (e.g., 0.1.0 → 0.1.1)

### Git Tags

```bash
# List all tags
git tag

# View tag details
git show v0.1.0

# Delete a tag (if you made a mistake)
git tag -d v0.1.0
git push origin :refs/tags/v0.1.0
```

## Private Repository Access

If your repository is private, you may need authentication:

### Option 1: SSH URLs (Recommended)

```bash
# Use SSH URL instead of HTTPS
uv add git+ssh://git@github.com/YOUR_USERNAME/nahuatl-frontmatter.git
```

Make sure you have SSH keys set up with GitHub:
https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### Option 2: Personal Access Token

1. Create token: GitHub → Settings → Developer settings → Personal access tokens
2. Use in URL:

```bash
uv add git+https://YOUR_TOKEN@github.com/YOUR_USERNAME/nahuatl-frontmatter.git
```

**Warning**: Don't commit tokens to your code!

## Troubleshooting

### "Repository not found"

- Check if repository is private and you have access
- Try SSH URL instead of HTTPS
- Verify GitHub username is correct

### "Could not find a version"

- Ensure you've pushed the tag: `git push origin v0.1.0`
- Check tag exists: `git ls-remote --tags origin`

### Cached old version

```bash
# Clear pip/uv cache
uv cache clean
pip cache purge

# Reinstall
uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git --reinstall
```

### Changes not showing up

- Did you commit and push? `git push`
- Did you tag the version? `git tag v0.1.1 && git push origin v0.1.1`
- Are you installing the correct tag/branch? Check `@v0.1.1` or `@main`

## Best Practices

1. **Always tag releases**: Use `v0.1.0`, `v0.1.1`, etc.
2. **Update version in pyproject.toml**: Keep it in sync with git tags
3. **Write meaningful commit messages**: Future you will thank you
4. **Test before tagging**: Run `uv run pytest tests/` before creating tags
5. **Use branches for experiments**: Create feature branches for big changes
6. **Document breaking changes**: Update README when API changes

## Advantages of This Approach

✅ **No path dependencies**: Install from anywhere  
✅ **Version control**: Use specific versions with tags  
✅ **Private or public**: Your choice  
✅ **Standard workflow**: Same as any Git package  
✅ **Easy updates**: Just push and tag  
✅ **Works with uv and pip**: Compatible with all tools  

## Next Steps

After initial setup:

1. Push to GitHub
2. Update README with your username
3. Test install from another project:
   ```bash
   cd ~/test-project
   uv init
   uv add git+https://github.com/YOUR_USERNAME/nahuatl-frontmatter.git
   ```
4. Start using in temoa, tagex, and other projects!

## Questions?

Common questions:

**Q: Can I still edit the code locally?**  
A: Yes! Just clone and edit. Push changes when ready.

**Q: How do I develop across multiple projects?**  
A: Use `uv pip install -e /path/to/nahuatl-frontmatter` for local editable install during development. Switch to Git URL when stable.

**Q: What if I want to unpublish?**  
A: Just delete the GitHub repository. But tags can't be "unpulled" from machines that already have them.

**Q: Can I make it public later?**  
A: Yes! GitHub Settings → Danger Zone → Change visibility

---

**Ready to deploy!** Follow Step 1-4 above and you'll be able to use this package in any project.
