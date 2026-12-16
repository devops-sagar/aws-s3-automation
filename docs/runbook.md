# Operations and troubleshooting

## Docker

Create the development config described in the README. For the local Compose file, ensure the referenced AWS credentials file exists and contains only credentials appropriate for this trusted container. A read-only mount still permits reading its contents.

```bash
mkdir -p logs uploads downloads
docker compose build
docker compose run --rm s3-manager list
```

## Terraform

Use a dedicated working directory and the correct state for the target account. Local state is excluded from Git. If another checkout already manages the bucket, reconnect to that state before planning. Never import one bucket into two active states.

In terraform/ create an ignored terraform.tfvars with bucket_name, aws_region and environment. Check variables.tf for naming restrictions specific to the original lab.

```bash
terraform init
terraform validate
terraform state list
```

For an existing, unmanaged bucket only, run `terraform import aws_s3_bucket.automation YOUR_BUCKET_NAME` and inspect `terraform plan`. Stop on unexpected deletion or replacement. Import tracks the bucket, not individual objects. Keep state and plan files private.

## Troubleshooting

| Symptom | Check |
|---|---|
| IllegalLocationConstraintException | For Ohio, set the client region and creation LocationConstraint to us-east-2. |
| Explicit SCP denial | Check the project region and organization policy. An IAM allow cannot override a deny. |
| Terraform GetBucketPolicy denied | Check bucket-scoped read access for the importing identity. |
| File not found | Check uploads/ versus upload/ and the current working directory. |
| No tests collected | Confirm tests/test_s3_manager.py is saved and run python -m pytest --collect-only. |
| Jenkins cannot find Python | Verify python3.13 on the selected agent and check its PATH. |

## Jenkins setup

Use a dedicated Jenkins workspace. The checkout stage clears that workspace before fetching SCM. Configure a Pipeline script from SCM job pointing at Jenkinsfile. The Unix agent must have python3.13 available on PATH. Keep real AWS credentials off the test agent.
