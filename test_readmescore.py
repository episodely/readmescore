from readmescore import score, grade
GOOD = "# Tool\n\n" + "This tool does a useful thing for developers who need it every day in many projects. " * 3 + "\n\n## Install\n\n```\npip install tool\n```\n\n## Usage\n\n```\ntool run\n```\n\n## Tests\n\nRun pytest.\n\n## Contributing\n\nPRs welcome.\n\n## License\n\nMIT license.\n" + "word " * 120
def test_good():
    n, missing = score(GOOD)
    assert n >= 90, missing
def test_empty():
    n, missing = score("")
    assert n == 0 and len(missing) == 10
def test_title_only():
    n, _ = score("# Hello\n")
    assert 0 < n < 30
def test_grade(): assert grade(95) == "A" and grade(10) == "F"
def test_missing_license():
    _, missing = score(GOOD.replace("License", "x").replace("license", "x"))
    assert any(k == "license" for k, _, _ in missing)

import pytest
from readmescore import main

def test_hash_comment_in_code_is_not_a_title():
    n, missing = score("```bash\n# install deps\npip x\n```\n")
    assert any(k == "title" for k, _, _ in missing)

def test_tilde_fence_hides_headings():
    _, missing = score("~~~\n## a\n## b\n## c\n~~~\n")
    assert any(k == "structure" for k, _, _ in missing)

def test_crlf_same_as_lf():
    assert score(GOOD.replace("\n", "\r\n")) == score(GOOD)

def test_unclosed_fence_does_not_crash():
    score("# T\n```\ncode never closed")

@pytest.mark.parametrize("t", ["\x00\x01", "#" * 10000, "\u202e# rtl", "word " * 200000, "```" * 5000, "##\n" * 5000])
def test_hostile_input_returns_bounded_score(t):
    n, missing = score(t)
    assert 0 <= n <= 100

def test_non_string():
    with pytest.raises(TypeError): score(None)

def test_cli_missing_file_and_min(tmp_path, capsys):
    assert main([str(tmp_path / "nope.md")]) == 2
    p = tmp_path / "R.md"; p.write_text("# x\n")
    assert main([str(p), "--min", "90"]) == 1
    assert main([str(p), "--json"]) == 0

def test_cli_bad_encoding(tmp_path):
    p = tmp_path / "R.md"; p.write_bytes(b"\xff\xfe\xfa")
    assert main([str(p)]) == 2
