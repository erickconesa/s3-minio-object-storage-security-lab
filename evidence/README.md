
# Technical Validation Evidence

This directory contains selected evidence from the original secure S3-compatible object storage laboratory.

All screenshots are sanitized to protect confidential infrastructure information.

## CT-01 — Infrastructure and Network Isolation

Validation of container hardening, private network isolation, persistent storage and host-level firewall restrictions.

![Network Isolation](ct01-network-isolation.png)

## CT-02 — Bucket Security

Validation of controlled anonymous access, private object protection and SHA-256 integrity verification.

![Bucket Security](ct02-bucket-security.png)

## CT-03 — CORS Validation

Validation of six different origins through 18 HTTP checks, demonstrating that only the verified frontend origin receives the expected CORS authorization headers.

![CORS Validation](ct03-cors-validation.png)

## CT-04 — IAM and Least Privilege

Validation of restricted service accounts, bucket-level permissions and administrative access restrictions.

Result: 29/29 successful validation checks.

![IAM Validation](ct04-iam-validation.png)

## CT-05 — Presigned URL Generation

Validation of temporary GET and PUT authorization using AWS Signature Version 4 and restricted service account credentials.

![Presigned URLs](ct05-presigned-urls.png)

## CT-06 — Secure File Transfer

Successful direct upload and download of a synthetic 1 MiB file without exposing S3 credentials to the transfer client.

File integrity was verified using SHA-256 and byte-for-byte comparison.

![Secure File Transfer](ct06-secure-file-transfer.png)

## Evidence Scope

These screenshots document the original validated educational laboratory.

The sanitized configurations and adapted source code published in this repository have not been independently validated end to end.

No real credentials or confidential customer data are included.
