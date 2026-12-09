
# Secure S3-Compatible Object Storage Lab

## Project Overview

Implementation of a secure S3-compatible object storage infrastructure using MinIO, Docker and Next.js, designed to demonstrate enterprise security principles, granular access control and secure digital asset management.

This project was developed as part of my Higher National Diploma in Networked Computer Systems Administration (ASIR).

## Technologies

![Linux](https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![MinIO](https://img.shields.io/badge/MinIO-C72E49?style=for-the-badge&logo=minio&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Amazon S3](https://img.shields.io/badge/S3_Compatible-569A31?style=for-the-badge&logo=amazons3&logoColor=white)

## Project Objectives

- Deploy an isolated S3-compatible object storage service.
- Build a custom MinIO container using a multi-stage Dockerfile.
- Implement persistent storage and private Docker networking.
- Configure controlled public and private storage buckets.
- Enforce strict CORS policies.
- Apply granular IAM policies and least-privilege access.
- Generate cryptographically signed temporary URLs.
- Validate direct file uploads and downloads without exposing S3 secrets.
- Verify file integrity using SHA-256.

## Architecture

```mermaid
flowchart TD
    C[Authorized Test Client]
    subgraph PRIVATE[Private Docker Network]
        B[Next.js Backend]
        M[MinIO Object Storage]
        S[Static Assets Bucket]
        D[Private Documents Bucket]
        V[(Persistent Volume)]

        C -->|Request Presigned URL| B
        B -->|Temporary Signed URL| C
        C -->|Direct Signed PUT / GET| M
        M --> S
        M --> D
        M --> V
    end

    F[Host Firewall - nftables] -.->|Block Direct Host Access| M
```

## Technical Implementation

| Control | Implementation | Status |
|---|---|---|
| CT-01 | MinIO provisioning and container hardening | Completed |
| CT-02 | Bucket segmentation and access policies | Completed |
| CT-03 | Strict CORS configuration | Completed |
| CT-04 | IAM and least-privilege service accounts | Completed |
| CT-05 | Next.js backend and presigned URLs | Completed |
| CT-06 | Secure file transfers and final audit | Completed |

## Security Features

- Private Docker network isolation.
- No published MinIO ports.
- Persistent storage volumes.
- Non-root container execution.
- Linux capability removal.
- No-new-privileges enforcement.
- Read-only secret mounts.
- Restricted service accounts.
- Granular bucket-level IAM policies.
- Verified CORS origin.
- AWS Signature Version 4.
- Temporary PUT and GET authorization.
- SHA-256 integrity verification.
- CPU and memory resource limits.
- Persistent nftables firewall rules.

## Validation Results

| Validation | Result |
|---|---:|
| Bucket access and integrity | 9/9 |
| CORS validation | 18/18 |
| IAM and administrative restrictions | 29/29 |
| Presigned URL generation and validation | 23/23 |
| Cryptographic security and expiration | 14/14 |
| **Total selected validation checks** | **93/93** |

### Secure Transfer Proof of Concept

A 1 MiB test file was successfully uploaded and downloaded using temporary presigned URLs.

- Direct PUT request: HTTP 200.
- Direct GET request: HTTP 200.
- SHA-256 integrity: verified.
- Byte-for-byte comparison: successful.
- Expired URLs: rejected.
- Modified signatures: rejected.
- Unauthorized private access: rejected.
- Root credentials exposed to the transfer client: none.

## Key Technical Skills

- Linux System Administration
- Container Security
- Docker and Docker Compose
- Object Storage Administration
- Identity and Access Management
- Network Security and Hardening
- Backend API Development
- S3-Compatible APIs
- Cryptographic Authentication
- Python Test Automation
- Infrastructure Troubleshooting
- Technical Documentation

## Project Scope

This project represents an isolated educational laboratory validated through automated HTTP and CLI-based tests.

Production deployment would require additional controls, including end-to-end TLS, individual user authorization, credential rotation and secure client connectivity.

Public browser integration was outside the validated scope.

## Security and Confidentiality

This repository is intended for educational and professional portfolio purposes.

Infrastructure identifiers, credentials, private configuration values and confidential company information must not be published.

All validation activities were performed using synthetic test data.


## Technical Documentation

| Document | Description |
|---|---|
| [Infrastructure Architecture](docs/architecture.md) | Network topology and component architecture |
| [Security Architecture](docs/security.md) | IAM, container hardening and security controls |
| [Deployment Guide](docs/deployment.md) | Laboratory deployment and validation procedures |

The original laboratory successfully completed 93 selected technical checks. The public repository contains sanitized configurations and adapted source code that require independent validation.


## Technical Evidence

Selected screenshots from the original laboratory demonstrate infrastructure isolation, IAM enforcement, CORS validation, presigned URL generation and secure file transfers.

[View Technical Validation Evidence](evidence/README.md)

### Secure File Transfer Demonstration

![Direct S3 PUT and GET Validation](evidence/ct06-secure-file-transfer.png)

The original laboratory successfully completed a direct 1 MiB upload and download with SHA-256 integrity verification and no S3 credentials exposed to the transfer client.



## Author

**Erick Conesa Pérez**

ASIR — Networked Computer Systems Administration

Professional interests: Linux, DevOps, Cloud Infrastructure, Cybersecurity and System Administration.
