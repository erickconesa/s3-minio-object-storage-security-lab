
# Laboratory Deployment Guide

## Important Notice

This guide describes the sanitized reference implementation.

The original educational infrastructure was successfully validated. The adapted public repository has not yet been independently tested end to end.

Use an isolated Linux test environment.

Do not apply these configurations directly to an existing production server.

## Requirements

- Linux with Docker Engine.
- Docker Compose v2.
- Git.
- OpenSSL.
- Node.js 24 and npm.
- Python 3.
- Compatible nftables installation.
- MinIO administration client (mc).

## 1. Clone the Repository

```bash
git clone https://github.com/erickconesa/s3-minio-object-storage-security-lab.git

cd s3-minio-object-storage-security-lab
```

## 2. Create the Private Network

Verify that the example subnet does not overlap with existing networks.

```bash
sudo docker network create \
  --driver bridge \
  --internal \
  --subnet 172.30.80.0/24 \
  secure_storage_network
```

The subnet must match the dedicated nftables configuration.

## 3. Create Persistent Storage

```bash
sudo docker volume create secure_minio_data
```

The storage volume must be writable by the MinIO runtime identity, UID/GID 1000.

Verify ownership and permissions before deployment.

## 4. Prepare Administrative Secrets

```bash
umask 077

mkdir -p secrets/backend

chmod 700 secrets secrets/backend

printf 'lab-root-%s' "$(openssl rand -hex 8)" \
  > secrets/minio_root_user

printf '%s' "$(openssl rand -hex 32)" \
  > secrets/minio_root_password

chmod 600 secrets/minio_root_user
chmod 600 secrets/minio_root_password
```

Ensure that MinIO's runtime UID can read the mounted credential files.

Never commit this directory to Git.

Generate secrets only during initial provisioning.

## 5. Build MinIO

Retrieve the historical source revision used in the original laboratory.

```bash
git clone --depth 1 \
  --branch RELEASE.2025-10-15T17-29-55Z \
  https://github.com/minio/minio.git \
  minio-src

git -C minio-src rev-parse HEAD
```

Expected revision:

```text
9e49d5e7a648f00e26f2246f4dc28e6b07f8c84a
```

Preserve Git metadata in the build context.

```bash
sed '/^\.git$/d' minio-src/.dockerignore \
  > configs/Dockerfile.minio.dockerignore
```

Build the custom image:

```bash
sudo docker build \
  --platform linux/amd64 \
  --file configs/Dockerfile.minio \
  --tag secure-minio:s08-v1 \
  minio-src
```

The original laboratory used a resource-limited Buildx builder.

Apply appropriate build resource limits for your host.

## 6. Deploy MinIO

Replace the example CORS origin with a verified laboratory frontend origin.

```bash
sudo docker compose \
  -f configs/compose.minio.yaml \
  config --quiet
```

```bash
sudo docker compose \
  -f configs/compose.minio.yaml \
  up -d --wait
```

Verify:

```bash
sudo docker ps

sudo docker network inspect \
  secure_storage_network \
  --format '{{.Internal}}'

sudo docker inspect secure-minio \
  --format '{{json .HostConfig.PortBindings}}'
```

Expected properties:

- Internal network: true.
- Published ports: none.
- Container status: healthy.

## 7. Configure Storage and IAM

Execute the following mc commands inside an authorized administrative environment connected to the private storage network.

Configure an administrative alias named `lab` using locally generated root credentials.

Create both buckets:

```bash
mc mb --ignore-existing lab/static-assets

mc mb --ignore-existing lab/private-documents
```

Apply bucket access policies:

```bash
mc anonymous set-json \
  /policies/static-assets-anonymous-read.json \
  lab/static-assets

mc anonymous set private \
  lab/private-documents
```

Register IAM policies:

```bash
mc admin policy create \
  lab static-assets-rw \
  /policies/iam/static-assets-rw.json

mc admin policy create \
  lab private-documents-rw \
  /policies/iam/private-documents-rw.json
```

The repository policies must be mounted read-only at `/policies`.

Create two independent IAM parent users and assign the corresponding policies.

Create separate service accounts under each parent identity.

Use `documents-svc` as the documents service account access identifier, matching the reference backend.

Generate a random 40-character hexadecimal service account secret.

Do not reuse administrative credentials.

## 8. Prepare Backend Secrets

Store the actual restricted documents service account credentials in:

```text
secrets/backend/s3_access
secrets/backend/s3_secret
```

Generate the laboratory authorization token:

```bash
openssl rand -hex 32 \
  > secrets/backend/presign_token
```

Apply restrictive permissions:

```bash
sudo chown 1001:1001 secrets/backend/*

sudo chmod 400 secrets/backend/*
```

The backend must not receive root credentials.

## 9. Generate the Dependency Lockfile

```bash
cd backend

npm install --package-lock-only \
  --ignore-scripts \
  --no-fund

cd ..
```

Review the generated package-lock.json before committing it.

The Dockerfile requires this lockfile for npm ci.

## 10. Build and Deploy the Backend

```bash
sudo docker build \
  --tag secure-nextjs:s08-v1 \
  backend
```

```bash
sudo docker compose \
  -f configs/compose.backend.yaml \
  config --quiet
```

```bash
sudo docker compose \
  -f configs/compose.backend.yaml \
  up -d --wait
```

Verify that both services are healthy.

## 11. Optional Host Firewall

The reference nftables rules are available in:

```text
configs/security/storage-firewall.nft
```

Validate compatibility and subnet configuration before applying any rule.

The systemd integration is documented in:

```text
configs/security/storage-firewall.service
```

Installing or restarting the firewall service may affect Docker availability because of its dependency configuration.

Review existing firewall policies and use a controlled maintenance environment.

## 12. Run Transfer Validation

The test client must be connected to the private storage network.

Assuming the Python image is already available locally:

```bash
sudo docker run --rm \
  --pull never \
  --network secure_storage_network \
  --cpus=0.5 \
  --memory=128m \
  --cap-drop=ALL \
  --security-opt no-new-privileges:true \
  --user 1001:1001 \
  --read-only \
  -e PYTHONDONTWRITEBYTECODE=1 \
  -v "$PWD/tests:/app:ro" \
  -v "$PWD/secrets/backend/presign_token:/run/secrets/presign_token:ro" \
  python:3.12-slim \
  python /app/validate_transfer.py
```

Repeat using:

```text
/app/validate_security.py
```

No S3 access keys or administrative credentials should be mounted in the test client.

## 13. Administrative Cleanup

The test scripts print the exact object paths created during validation.

Remove only those specific test objects using an authorized administrative client.

Do not grant DeleteObject permission to the application service account.

## Final Verification

Confirm the following:

- MinIO and Next.js containers are healthy.
- Storage network is internal.
- No host ports are published.
- Administrative credentials remain isolated.
- Temporary signed transfers operate correctly.
- Unauthorized requests are rejected.
- Downloaded content matches the original.
- Temporary objects are removed.
- Resource limits remain enforced.
