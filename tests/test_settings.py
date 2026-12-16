import runpy
import pytest


@pytest.mark.parametrize("key,value,message", [
    ("APP_ENV", "unknown", "Unsupported environment"),
    ("AWS_REGION", " ", "AWS_REGION"),
    ("S3_BUCKET_NAME", "", "S3_BUCKET_NAME"),
    ("LOG_LEVEL", "LOUD", "LOG_LEVEL")
])
def test_invalid_settings(monkeypatch, key, value, message):
    monkeypatch.setenv(key, value)
    with pytest.raises(ValueError, match=message):
        runpy.run_module("settings")


def test_qa_override(monkeypatch, capsys):
    monkeypatch.setenv("APP_ENV", " QA ")
    monkeypatch.setenv("S3_BUCKET_NAME", "demo-qa")
    config = runpy.run_module("settings", run_name="__main__")
    assert config["ENVIRONMENT"] == "qa"
    assert "demo-qa" in capsys.readouterr().out
