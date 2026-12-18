"""Unit tests for the automated evidence parser."""
from services.evidence_parser import parse_aws_iam, parse_file


def _base() -> dict:
    return {
        "report_type": "aws_iam",
        "root_account": {"mfa_enabled": True, "access_keys": 0},
        "users": [
            {"username": "a", "mfa_enabled": True, "privileged": True,
             "access_keys": [{"key_id": "k1", "age_days": 30}]},
            {"username": "b", "mfa_enabled": True, "privileged": False,
             "access_keys": []},
        ],
    }


def test_all_pass():
    res = parse_aws_iam(_base())
    assert res["metrics"]["mfa_pct"] == 100.0
    assert res["metrics"]["root_mfa"] is True
    assert res["overall_pass"] is True
    assert all(c["passed"] for c in res["checks"])


def test_missing_mfa_fails():
    data = _base()
    data["users"][1]["mfa_enabled"] = False
    res = parse_aws_iam(data)
    assert res["metrics"]["mfa_pct"] == 50.0
    assert res["overall_pass"] is False
    failed = [c for c in res["checks"] if not c["passed"]]
    assert any("MFA adoption" in c["rule"] for c in failed)


def test_stale_keys_detected():
    data = _base()
    data["users"][0]["access_keys"][0]["age_days"] = 120
    res = parse_aws_iam(data)
    stale = next(c for c in res["checks"] if "stale" in c["rule"].lower())
    assert stale["passed"] is False
    assert len(res["metrics"]["stale_keys"]) == 1


def test_root_mfa_missing_fails_critical():
    data = _base()
    data["root_account"] = {"mfa_enabled": False, "access_keys": 1}
    res = parse_aws_iam(data)
    root_check = next(c for c in res["checks"] if "Root account" in c["rule"])
    assert root_check["passed"] is False
    assert res["overall_pass"] is False


def test_parse_file_json(tmp_path):
    path = tmp_path / "iam.json"
    import json
    path.write_text(json.dumps(_base()))
    res = parse_file(path.read_bytes(), "iam.json")
    assert res["source"] == "aws_iam"
