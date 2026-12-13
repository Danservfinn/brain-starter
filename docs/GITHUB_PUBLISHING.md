# GitHub Publishing

This repo is intended to be published as a public or private GitHub repository after review.

## Pre-Publish Checklist

```bash
git status --short
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
python -m unittest discover -s tests
python -m build
```

Review:

- no private vault content;
- no generated private graph output;
- no secrets or `.env` files;
- no machine-specific paths except examples;
- README install command has the final GitHub owner/repo.

## Create Remote

Choose visibility intentionally.

```bash
gh repo create Danservfinn/brain-starter --public --source . --push
```

Private first:

```bash
gh repo create Danservfinn/brain-starter --private --source . --push
```

After publication, install from the remote:

```bash
pipx install git+https://github.com/Danservfinn/brain-starter.git
```
