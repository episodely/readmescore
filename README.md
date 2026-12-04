# readmescore

Score a README out of 100 and get a list of what to add, ranked by points. Pure Python, no dependencies, runs offline.

```
$ python readmescore.py README.md
README score: 65/100 (grade C)
  -20  A usage section or code examples
  -10  A license mention
   -5  How to run tests
```

Use it in CI to keep docs from rotting:

```
python readmescore.py README.md --min 80
```

## Install

```
pip install readmescore
```

Or copy `readmescore.py` into your project, it has no dependencies.

## Checks (points)

title 10, short description 10, install 15, usage 20, code block 10, license 10, tests 5, contributing 5, 3+ sections 10, sensible length 5.

It measures structure, not writing quality. A high score means a reader can find the basics, not that the prose is good. Use `--json` for tooling. Fenced code blocks (including an unclosed fence to the end of the file) never count as sections. A UTF-8 BOM is ignored, and a missing file, a directory or non-UTF-8 input exits 2 with one line on stderr, never a traceback.

```
python -m pytest
```

MIT licensed.
