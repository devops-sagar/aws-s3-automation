# Release test results

26 tests passed under Linux with Python 3.12.16. The suite executed all measured statements in s3_manager.py and settings.py. This measures statement coverage, not every branch, live IAM authorization or deployed infrastructure. See [pytest output](pytest.txt).

The 15 added cases exercise command dispatch, pagination, creating a missing download directory, invalid download keys, configuration validation, QA selection and the CLI entry point.

# Original development run

The development run on macOS with Python 3.13.18 collected 11 tests. All 11 passed in 0.11 seconds with coverage enabled.

| Module | Statements | Missed | Coverage |
|---|---:|---:|---:|
| s3_manager.py | 88 | 9 | 90% |
| settings.py | 28 | 8 | 71% |
| Combined | 116 | 17 | 85% |

The suite covered upload, missing input, populated and empty listings, download, hashing, matching and mismatched files, confirmed and cancelled deletion, and an access-denied response. The uncovered statements included configuration validation and CLI dispatch paths.

A separate live development check in us-east-2 returned HTTP 200 and listed two 47-byte objects. This verifies listing access only. The table records a local run. Use the Jenkins JUnit and coverage XML artifacts for results tied to a specific build.
