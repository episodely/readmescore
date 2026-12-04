"""Score a README and say what is missing."""
import re, sys, argparse, json

CHECKS = [
    ("title", 10, "A top-level # title", lambda t: bool(re.search(r"^#\s+\S", t, re.M))),
    ("description", 10, "A short description under the title (at least 15 words before the first ##)", lambda t: len(re.split(r"^##\s", t, maxsplit=1, flags=re.M)[0].split()) >= 15),
    ("install", 15, "An install or getting started section", lambda t: bool(re.search(r"^#+\s*.*(install|getting started|setup|quick ?start)", t, re.M | re.I)) or "pip install" in t or "npm install" in t),
    ("usage", 20, "A usage section or code examples", lambda t: bool(re.search(r"^#+\s*.*(usage|example|how to)", t, re.M | re.I)) or t.count("```") >= 2),
    ("code", 10, "At least one fenced code block", lambda t: t.count("```") >= 2),
    ("license", 10, "A license mention", lambda t: bool(re.search(r"licen[sc]e", t, re.I))),
    ("tests", 5, "How to run tests", lambda t: bool(re.search(r"\b(pytest|npm test|go test|cargo test|unittest|make test)\b", t, re.I))),
    ("contributing", 5, "Contributing notes or a link to them", lambda t: bool(re.search(r"contribut", t, re.I))),
    ("structure", 10, "At least 3 section headings", lambda t: len(re.findall(r"^##\s", t, re.M)) >= 3),
    ("length", 5, "Between 150 and 3000 words", lambda t: 150 <= len(t.split()) <= 3000),
]

HEADING_CHECKS = {"title", "description", "install", "usage", "structure"}
FENCE = re.compile(r"^[ ]{0,3}(```|~~~).*?^[ ]{0,3}\1[ \t]*$", re.M | re.S)

FENCE_OPEN = re.compile(r"^[ ]{0,3}(```|~~~)", re.M)

def _prose(text):
    """Text with fenced code blocks removed, so '# comment' lines in code are not headings.

    An unclosed fence swallows the rest of the file, as real markdown does.
    """
    t = FENCE.sub("", text)
    m = FENCE_OPEN.search(t)
    return t[:m.start()] if m else t

def score(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    text = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    got, missing = 0, []
    for key, pts, msg, fn in CHECKS:
        if key in HEADING_CHECKS:
            ok = fn(_prose(text))
        else:
            ok = fn(text)
        if ok:
            got += pts
        else:
            missing.append((key, pts, msg))
    total = sum(c[1] for c in CHECKS)
    return round(100 * got / total), missing

def grade(n):
    return "A" if n >= 90 else "B" if n >= 75 else "C" if n >= 60 else "D" if n >= 40 else "F"

def main(argv=None):
    ap = argparse.ArgumentParser(prog="readmescore")
    ap.add_argument("file", nargs="?", default="README.md")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min", type=int, default=0, help="exit 1 if score is below this")
    a = ap.parse_args(argv)
    try:
        with open(a.file, "rb") as fh:
            data = fh.read()
    except FileNotFoundError:
        print(f"readmescore: no such file: {a.file}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"readmescore: is a directory: {a.file}", file=sys.stderr)
        return 2
    except PermissionError:
        print(f"readmescore: permission denied: {a.file}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"readmescore: could not read {a.file}: {exc.strerror or exc}", file=sys.stderr)
        return 2
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        print(f"readmescore: {a.file} is not valid UTF-8 (byte {exc.start}); convert it to UTF-8 first", file=sys.stderr)
        return 2
    n, missing = score(text)
    if a.json:
        print(json.dumps({"score": n, "grade": grade(n), "missing": [dict(check=k, points=p, advice=m) for k, p, m in missing]}, indent=2))
    else:
        print(f"README score: {n}/100 (grade {grade(n)})")
        for k, p, m in sorted(missing, key=lambda x: -x[1]):
            print(f"  -{p:>2}  {m}")
    return 1 if n < a.min else 0

if __name__ == "__main__":
    sys.exit(main())
