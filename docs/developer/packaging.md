# Packaging and publishing

How to build and publish TaskMajor to TestPyPI / PyPI.

## Quick steps

### 1. Build locally

```bash
python -m pip install --upgrade build twine
python -m build
```

### 2. Test the installation

```bash
python -m pip install dist/*
python -c "import taskmajor; print(taskmajor.__name__)"
```

### 3. Publish to TestPyPI

```bash
python -m twine upload --repository testpypi dist/*
```

### 4. Publish to PyPI

```bash
python -m twine upload dist/*
```

## Notes

- Profiles and default config files are included via `MANIFEST.in` and the `hatch build.include` option.
- Do not bundle user data (`~/.taskrc`, `~/.task`); document the default paths and environment variables for overrides.
- Use `README_PYPI.md` as the `long_description` in `pyproject.toml` so the PyPI page stays lightweight.
