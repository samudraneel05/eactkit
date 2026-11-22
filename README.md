# eactkit

Convert plain UTF-8 text into notes a Casio calculator can read — fully offline, no external tools or websites required.

`eactkit` generates e-Activity files, BASIC catalog programs and main-memory archives from any text file, including math-heavy notes: Greek letters, fractions, roots, sums, integrals, matrices and super/subscripts are mapped onto the Casio character set.

## Formats

| Format | Kind | Output |
|---|---|---|
| `g2e` | e-Activity (default) | opened in E-ACT |
| `g1e` | e-Activity (mono) | opened in E-ACT |
| `g3e` | e-Activity (fx-CG) | opened in E-ACT |
| `cat` | FA-124 catalog BASIC pager | run in PRGM |
| `g1m` | main-memory program archive | run in PRGM |
| `eam` | editable source/interchange | reload to convert later |

## Install

```bash
pip install eactkit
```

## Usage

```bash
eact notes.txt                    # notes.g2e  (g2e is default)
eact notes.txt -f g3e             # fx-CG e-Activity
eact notes.txt -f g1e             # mono e-Activity
eact notes.txt -f cat             # FA-124 .cat BASIC pager
eact notes.txt -f g1m             # main-memory archive
eact notes.txt --eam              # also write notes.g2e.eam (editable source)
eact notes.g2e.eam -f cat         # reload an .eam source, reconvert
eact notes.txt -o out.g2e -t TITLE
```

### Python API

```python
import eact

g2e_bytes = eact.convert("notes.txt", "g2e", title="CHAP1")
data, title = eact.load_eam("notes.g2e.eam")   # parse an .eam source
```

### Markup

Inside text files, Eact Maker-style escapes produce calculator glyphs:

```
\sqrt{x}   \frac{a}{b}   ^{sup}   _{sub}
\sum{v}{lo}{hi}{expr}    \int{lo}{hi}{expr}
\mat{a&b}{c&d}           \pi;  \\  (literal backslash)
```

Unicode math characters (α β γ Σ π ≤ ≥ ≠ × ÷ √ → …) work directly.

## Development

```bash
git clone https://github.com/samudraneel05/eactkit
cd eactkit
pip install -e .

python3 -m unittest discover -s tests   # unit tests
python3 tests/verify.py                 # fixture checks (g1e/g2e/g3e)
```

Pure stdlib, zero dependencies, Python ≥3.9.

## License

MIT — see [LICENSE](LICENSE).
