
# Infrastructure Architecture

## Overview

This laboratory implements an isolated S3-compatible object storage infrastructure with granular identity management and temporary cryptographic authorization.

The architecture separates storage services, backend authorization and client-side file transfers.

## Infrastructure Components

| Component | Responsibility |
|---|---|
| Linux | Infrastructure host |
| Docker | Container runtime |
| Docker Compose | Service orchestration |
| MinIO | S3-compatible object storage |
| Next.js | Presigned URL authorization backend |
| AWS SDK v3 | S3 request signing |
| Python | Automated security validation |
| nftables | Host-level network restrictions |
| systemd | Persistent firewall configuration |

## Network Architecture

```mermaid
flowchart TD
    H[Linux Host]
    F[nftables Firewall]

    subgraph NET[Private Docker Network]
        C[Authorized Test Client]
        B[Next.js Backend]
        M[MinIO Storage]
        A[Static Assets]
        D[Private Documents]
        V[(Persistent Volume)]

        C -->|Request authorization| B
        B -->|Presigned URL| C
        C -->|Direct signed PUT or GET| M
        M --> A
        M --> D
        M --> V
    end

    H --> F
    F -.->|Block direct host access| M
```

## Storage Segmentation

Two independent buckets provide logical separation:

### static-assets

- Controlled anonymous object retrieval.
- No anonymous listing.
- No anonymous upload.
- No anonymous deletion.

### private-documents

- No anonymous access.
- Restricted service account permissions.
- Temporary signed authorization for client transfers.
- Application-level object prefix restrictions.

## Identity Architecture

```mermaid
flowchart TD
    R[Administrative Identity]
    R --> AP[Assets IAM Parent]
    R --> DP[Documents IAM Parent]
    AP --> AS[Assets Service Account]
    DP --> DS[Documents Service Account]
    AS --> AB[Static Assets Bucket]
    DS --> DB[Private Documents Bucket]
    DS --> BE[Next.js Backend]
```

Administrative credentials are reserved for provisioning.

Application operations use restricted service accounts.

## Transfer Architecture

```mermaid
sequenceDiagram
    participant C as Test Client
    participant B as Next.js Backend
    participant M as MinIO

    C->>B: Authorized presign request
    B->>B: Validate input and sign request
    B-->>C: Temporary presigned URL
    C->>M: Direct signed PUT
    M-->>C: HTTP 200
    C->>B: Request GET authorization
    B-->>C: Temporary presigned GET URL
    C->>M: Direct signed GET
    M-->>C: File content
    C->>C: SHA-256 integrity verification
```

File content is transferred directly between the client and the storage service.

The backend generates temporary authorization without acting as a file transfer proxy.

## Resource Management

| Service | CPU Limit | Memory Limit |
|---|---:|---:|
| MinIO | 1 CPU | 512 MiB |
| Next.js | 1 CPU | 256 MiB |
| Temporary test client | 0.5 CPU | 128 MiB |

Additional controls include process limits, log rotation and non-root container execution.

## Architectural Scope

The original implementation was validated inside an isolated educational Docker environment.

This public repository contains sanitized reference configurations and adapted source code.

Public browser integration, production availability, horizontal scaling and end-to-end TLS are outside the validated scope.
