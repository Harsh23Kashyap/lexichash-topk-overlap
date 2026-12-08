import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import analyze  # noqa: E402
import run_extension  # noqa: E402


def test_preflight_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == ["no seal: results/freeze.json missing"]


def test_preflight_refuses_changed_file_and_existing_output(tmp_path):
    (tmp_path / "a.txt").write_text("x")
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    (tmp_path / "results" / "extension").mkdir()
    probs = run_extension.preflight(str(tmp_path))
    assert "changed: a.txt" in probs
    assert any("never overwritten" in p for p in probs)


def test_verdict_rules():
    assert analyze.verdict({"mean": 0.05, "ci95": [0.03, 0.07]}) == "supported"
    assert analyze.verdict({"mean": 0.015, "ci95": [0.005, 0.025]}) == "inconclusive"
    assert analyze.verdict({"mean": 0.0, "ci95": [-0.005, 0.005]}) == "tie"
    assert analyze.verdict({"mean": -0.05, "ci95": [-0.07, -0.03]}) == "refuted"
