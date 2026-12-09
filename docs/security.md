
# Security Architecture and Controls

## Security Objectives

- Minimize infrastructure exposure.
- Protect administrative credentials.
- Enforce least-privilege access.
- Restrict cross-origin requests.
- Provide temporary cryptographic authorization.
- Verify object integrity.
- Limit infrastructure resource consumption.

## Network Isolation

MinIO and the Next.js backend operate exclusively inside a dedicated internal Docker network.

Neither service publishes ports on the host.

A dedicated nftables table restricts direct host access to MinIO TCP ports 9000 and 9001.

A systemd service provides persistent firewall configuration.

The firewall is a defense-in-depth mechanism and does not replace IAM.

## Container Hardening

The infrastructure implements:

- Non-root execution.
- Linux capability removal.
- No-new-privileges enforcement.
- CPU and memory limitations.
- Read-only backend filesystem.
- Read-only credential mounts.
- Temporary writable filesystems.
- Controlled log rotation.
- Multi-stage image construction.

## Credential Management

Administrative and application credentials are separated.

Root credentials are reserved for infrastructure provisioning and administration.

The backend receives only:

- Restricted S3 access key.
- Restricted S3 secret key.
- Laboratory authorization token.

Credentials are supplied through runtime files and excluded from source control and build contexts.

The transfer client receives only the laboratory authorization token.

Presigned URLs are temporary bearer authorizations and must also be protected from disclosure.

## Least-Privilege IAM

Two independent IAM policies restrict service accounts to their assigned storage buckets.

| Operation | Own Bucket | Other Bucket |
|---|---|---|
| GetObject | Allowed | Denied |
| PutObject | Allowed | Denied |
| DeleteObject | Denied | Denied |
| ListBucket | Denied | Denied |
| Administration | Denied | Denied |

Authenticated cross-bucket operations were rejected in the original laboratory.

Anonymous reads from the static assets bucket are independently permitted.

PutObject permits overwriting existing objects.

## CORS Policy

The storage service authorizes a single verified frontend origin.

The policy distinguishes between:

- HTTPS and HTTP.
- Different hostnames.
- Different ports.
- Unauthorized external origins.
- Null origins.

CORS controls browser cross-origin access. It does not replace network isolation or storage authentication.

The original configuration was validated through HTTP requests and preflight checks.

## Presigned URL Security

The backend uses AWS Signature Version 4 to generate temporary S3 authorization.

Application restrictions include:

- GET and PUT methods only.
- Fixed private storage bucket.
- Restricted object prefix.
- Filename validation.
- Expiration between 1 and 300 seconds.
- Request size limits.
- Shared laboratory bearer authorization.
- Constant-time token comparison.
- Generic error responses.
- Cache-Control: no-store.

The object prefix is an application-level restriction, not a separate IAM boundary.

## Security Validation

The original laboratory demonstrated rejection of:

- Unsigned private object access.
- Invalid authorization tokens.
- Unauthorized operations.
- Cross-bucket authenticated access.
- Administrative requests by service accounts.
- Modified cryptographic signatures.
- Modified object paths.
- Modified expiration parameters.
- HTTP method mismatches.
- Expired PUT and GET authorization.

## Integrity Verification

SHA-256 hashes and byte-for-byte comparisons were used to verify downloaded objects.

Integrity verification confirms matching content but does not independently establish authenticity.

## Operational Limitations

This laboratory is not a production-ready deployment.

Production environments would require:

- End-to-end TLS.
- Individual user authentication.
- Object-level authorization.
- Credential rotation.
- Request rate limiting.
- Object size restrictions.
- Monitoring and alerting.
- Backup and disaster recovery.
- Maintained and supported software versions.
- Independent security assessment.

The shared laboratory token must not be exposed in frontend JavaScript.

Historical software versions are retained for educational reproducibility, not as production security recommendations.

## Responsible Disclosure

This repository excludes real credentials, confidential infrastructure identifiers and internal company documentation.

Only synthetic test data should be used.
