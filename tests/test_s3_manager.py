import hashlib
import sys
import pytest

from unittest.mock import patch
from botocore.exceptions import ClientError

# Replace the AWS client before importing our application
with patch("boto3.client"):
    import s3_manager


@pytest.fixture
def mock_s3():
    with patch("s3_manager.s3") as mock_client:
        yield mock_client


# Test 1: Successful file upload
def test_upload_success(mock_s3, tmp_path):

    file = tmp_path / "test.txt"
    file.write_text("AWS automation project")

    s3_manager.upload_file(str(file))

    mock_s3.upload_file.assert_called_once_with(
        str(file),
        s3_manager.BUCKET_NAME,
        "uploads/test.txt"
    )


# Test 2: Missing local file
def test_upload_missing_file(mock_s3, tmp_path):

    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        s3_manager.upload_file(str(missing_file))

    mock_s3.upload_file.assert_not_called()


# Test 3: List S3 objects
def test_list_objects(mock_s3, capsys):

    paginator = mock_s3.get_paginator.return_value

    paginator.paginate.return_value = [
        {
            "Contents": [
                {"Key": "uploads/test.txt", "Size": 47},
                {"Key": "uploads/demo.txt", "Size": 100}
            ]
        }
    ]

    s3_manager.list_objects()

    output = capsys.readouterr().out

    assert "uploads/test.txt" in output
    assert "uploads/demo.txt" in output
    assert "47 bytes" in output

    mock_s3.get_paginator.assert_called_once_with(
        "list_objects_v2"
    )


# Test 4: Empty S3 bucket
def test_empty_bucket(mock_s3, capsys):

    paginator = mock_s3.get_paginator.return_value
    paginator.paginate.return_value = [{}]

    s3_manager.list_objects()

    output = capsys.readouterr().out

    assert output == ""


# Test 5: Download file
def test_download_success(mock_s3):

    s3_manager.download_file("uploads/test.txt")

    mock_s3.download_file.assert_called_once_with(
        s3_manager.BUCKET_NAME,
        "uploads/test.txt",
        "downloads/test.txt"
    )


# Test 6: SHA-256 calculation
def test_sha256(tmp_path):

    file = tmp_path / "test.txt"
    file.write_bytes(b"Hello AWS")

    expected_hash = hashlib.sha256(
        b"Hello AWS"
    ).hexdigest()

    actual_hash = s3_manager.calculate_sha256(file)

    assert actual_hash == expected_hash


# Test 7: Successful integrity verification
def test_integrity_success(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    original = tmp_path / "test.txt"
    original.write_text("AWS automation")

    downloads = tmp_path / "downloads"
    downloads.mkdir()

    downloaded = downloads / "test.txt"
    downloaded.write_text("AWS automation")

    s3_manager.verify_integrity(str(original))


# Test 8: File integrity failure
def test_integrity_failure(tmp_path, monkeypatch):

    monkeypatch.chdir(tmp_path)

    original = tmp_path / "test.txt"
    original.write_text("Original content")

    downloads = tmp_path / "downloads"
    downloads.mkdir()

    downloaded = downloads / "test.txt"
    downloaded.write_text("Modified content")

    with pytest.raises(ValueError):
        s3_manager.verify_integrity(str(original))


# Test 9: Confirmed deletion
def test_delete_confirmed(mock_s3):

    with patch("builtins.input", return_value="yes"):
        s3_manager.delete_file("uploads/test.txt")

    mock_s3.delete_object.assert_called_once_with(
        Bucket=s3_manager.BUCKET_NAME,
        Key="uploads/test.txt"
    )


# Test 10: Cancelled deletion
def test_delete_cancelled(mock_s3):

    with patch("builtins.input", return_value="no"):
        s3_manager.delete_file("uploads/test.txt")

    mock_s3.delete_object.assert_not_called()


# Test 11: AWS AccessDenied error through CLI
def test_access_denied(mock_s3, monkeypatch):

    mock_s3.get_paginator.return_value.paginate.side_effect = (
        ClientError(
            {
                "Error": {
                    "Code": "AccessDenied",
                    "Message": "Access Denied"
                }
            },
            "ListObjectsV2"
        )
    )

    monkeypatch.setattr(
        sys,
        "argv",
        ["s3_manager.py", "list"]
    )

    with pytest.raises(SystemExit) as error:
        s3_manager.main()

    assert error.value.code == 1

@pytest.mark.parametrize("command,handler", [
    ("upload", "upload_file"), ("download", "download_file"),
    ("verify", "verify_integrity"), ("delete", "delete_file")
])
def test_dispatch(monkeypatch, command, handler):
    monkeypatch.setattr(sys, "argv", ["s3_manager.py", command, "uploads/demo"])
    with patch.object(s3_manager, handler) as call:
        s3_manager.main()
        call.assert_called_once_with("uploads/demo")


def test_pagination(mock_s3, capsys):
    pager = mock_s3.get_paginator.return_value
    pager.paginate.return_value = [
        {"Contents": [{"Key": key, "Size": 5}]} for key in ["a", "b"]
    ]
    s3_manager.list_objects()
    assert capsys.readouterr().out.splitlines() == ["a - 5 bytes", "b - 5 bytes"]


def test_clean_download(mock_s3, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    s3_manager.download_file("uploads/demo")
    assert (tmp_path / "downloads").is_dir()


@pytest.mark.parametrize("key", ["", "folder/", ".."])
def test_invalid_download(mock_s3, key):
    with pytest.raises(ValueError):
        s3_manager.download_file(key)
    mock_s3.download_file.assert_not_called()


def test_cli_entrypoint(monkeypatch, capsys):
    import runpy
    monkeypatch.setattr(sys, "argv", ["s3_manager.py", "list"])
    with patch("boto3.client") as client:
        client.return_value.get_paginator.return_value.paginate.return_value = [
            {"Contents": [{"Key": "demo", "Size": 1}]}
        ]
        runpy.run_module("s3_manager", run_name="__main__")
        assert "demo - 1 bytes" in capsys.readouterr().out
