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

# --- regression tests for the 0.2.0 hardening pass ---

def test_bom_does_not_cost_points():
    assert score("\ufeff" + GOOD) == score(GOOD)

def test_unclosed_fence_swallows_rest():
    # heading-based checks no longer see sections inside an unclosed fence;
    # body-mention checks (license, tests) scan raw text by design
    _, missing = score("# T\n```\n## Install\n## Usage\n## License\n")
    keys = {k for k, _, _ in missing}
    assert {"install", "usage", "structure"} <= keys

def test_closed_fence_still_hides_headings():
    _, missing = score("# T\n```\n## Install\n```\n")
    assert any(k == "install" for k, _, _ in missing)

def test_cli_bom_file(tmp_path, capsys):
    p = tmp_path / "R.md"
    p.write_bytes(b"\xef\xbb\xbf" + GOOD.encode("utf-8"))
    assert main([str(p)]) == 0
    assert "Traceback" not in capsys.readouterr().err

def test_cli_directory_is_clean(tmp_path, capsys):
    assert main([str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert "is a directory" in err and "Traceback" not in err

def test_cli_missing_file_message(tmp_path, capsys):
    assert main([str(tmp_path / "nope.md")]) == 2
    err = capsys.readouterr().err
    assert "no such file" in err and "Traceback" not in err

def test_cli_bad_encoding_message(tmp_path, capsys):
    p = tmp_path / "R.md"; p.write_bytes(b"\xff\xfe\xfa")
    assert main([str(p)]) == 2
    err = capsys.readouterr().err
    assert "UTF-8" in err and "Traceback" not in err

def test_cli_json_shape(tmp_path, capsys):
    import json as _json
    p = tmp_path / "R.md"; p.write_text(GOOD)
    assert main([str(p), "--json"]) == 0
    data = _json.loads(capsys.readouterr().out)
    assert set(data) == {"score", "grade", "missing"}
    assert all(set(m) == {"check", "points", "advice"} for m in data["missing"])
