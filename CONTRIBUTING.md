# Contributing

Thanks for your interest. This project is small and aims to stay that way — here's how to help.

## Reporting bugs / requesting formats

Open a GitHub issue with:

- the exact command you ran and the input file (or a minimal version of it),
- what the tool produced vs what you expected,
- if it's a wrong-output bug: a reference file from Eact Maker or the calculator itself, if you have one.

For new-format requests, a spec link (planet-casio wiki, Cahute docs) plus a sample file is the fastest path to an implementation.

## Setup

```bash
git clone https://github.com/samudraneel05/eactkit
cd eactkit
pip install -e .
```

## Tests

```bash
python3 -m unittest discover -s tests   # unit tests
python3 tests/verify.py                 # fixture checks (g1e/g2e/g3e)
```

Both must pass before a PR is merged. If you add a format or fix an encoder, add a fixture under `tests/fixtures/` and a test in `tests/test_eact.py`.

## Conventions

- stdlib only — the package has zero runtime dependencies and should stay that way
- Python ≥3.9 support
- keep output byte-compatible with the real encoders where possible; charset/pagination quirks are deliberate, not bugs — leave a comment when in doubt
- small, focused commits and PRs

## Release process (maintainer)

Releases are built and published to PyPI automatically by the `release.yml` workflow when a version tag is pushed (`git tag vX.Y.Z && git push --tags`), via PyPI trusted publishing — no API tokens involved.
