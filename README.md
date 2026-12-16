# AWS S3 automation CLI

Upload a file, download it from S3, and compare both copies with SHA-256. The CLI also lists objects across multiple pages and asks for confirmation before deleting a key.

26 tests passed · 100% statement coverage across two Python modules

**Python 3.13 · Boto3 · pytest · Docker · Terraform · Jenkins**

[Runbook](docs/runbook.md) · [Test results](docs/results.md)

## How it works

```mermaid
flowchart TD
  A[CLI arguments] --> B{Command}
  B -->|verify| C[Local SHA-256 comparison]
  B -->|upload, download, list, delete| D[Boto3 S3 client]
  E[Environment and dotenv settings] --> D
  F[AWS credential provider chain] --> D
  D --> G[Amazon S3 bucket]
  H[Terraform state] -->|Tracks bucket configuration| G
  C --> I[Logs and exit status]
  D --> I
```

## Run the tests first

From the repository root, with Python 3.13 installed, run

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest tests -q --cov=s3_manager --cov=settings --cov-report=term-missing --cov-fail-under=85
```

The suite mocks the S3 client. It checks call arguments and error handling without requiring a live bucket. Actual IAM permissions need a separate live check.

## Try a round trip

Use an existing development bucket and an authorized AWS profile. Copy `config/.env.example` to `config/.env.dev` and fill in the bucket name and its region. Exported variables override the file. Keep credentials outside the repository.

```bash
export APP_ENV=dev
python s3_manager.py list
mkdir -p uploads downloads
sample="uploads/demo-$(date +%s).txt"
printf 'S3 round trip\n' > "$sample"
python s3_manager.py upload "$sample" &&
python s3_manager.py download "$sample" &&
python s3_manager.py verify "$sample"
```

The upload key is `uploads/<filename>`. Reusing a key can replace an object. Download saves to `downloads/<filename>`, so keys from different prefixes can collide locally. Verification compares two local files. Download again before verifying if the remote object might have changed.

Optional cleanup in the same shell uses `python s3_manager.py delete "$sample"`. Check the printed bucket and key before confirming. AWS storage and request charges may apply.

## Continuous integration

Configure a Jenkins Pipeline from SCM with the included Jenkinsfile on a Unix agent with Python 3.13, Git, Pipeline, Timestamper, HTML Publisher and JUnit. Jenkins checks out the source, runs mocked tests, publishes JUnit results and archives the package only after the coverage gate passes. Deployment is separate.
