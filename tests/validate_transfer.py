
# ============================================================
# Secure Object Storage Lab
# Direct PUT/GET and SHA-256 integrity validation
# Author: Erick Conesa Pérez
# ============================================================

import hashlib
import time
import uuid

from pathlib import Path

from presign_client import (
    request_presigned_url,
    storage_request
)

FILE_SIZE = 1024 * 1024

filename = f"transfer-{uuid.uuid4().hex}.txt"

pattern = b"Secure Object Storage - Synthetic Test Data\n"

payload = (
    pattern * (FILE_SIZE // len(pattern) + 1)
)[:FILE_SIZE]

original_hash = hashlib.sha256(payload).hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


print("=== SECURE OBJECT STORAGE LAB ===")
print("=== DIRECT TRANSFER VALIDATION ===")

# Verify that storage credentials are not mounted.
for secret in (
    "s3_access",
    "s3_secret",
    "minio_root_user",
    "minio_root_password"
):
    require(
        not Path(f"/run/secrets/{secret}").exists(),
        f"Unexpected storage secret: {secret}"
    )

print("Storage credential mounts: NOT DETECTED")
print(f"Test object: {filename}")
print(f"Original size: {len(payload)} bytes")
print(f"Original SHA-256: {original_hash}")

# Request a temporary PUT URL.
put_url = request_presigned_url(
    "PUT",
    filename,
    300
)

print("PUT authorization: SUCCESS")

# Transfer directly to MinIO.
started = time.monotonic()

status, _ = storage_request(
    "PUT",
    put_url,
    payload
)

upload_time = time.monotonic() - started

require(status == 200, f"PUT failed: HTTP {status}")

print(f"Direct PUT: HTTP {status}")
print(f"Upload duration: {upload_time:.3f}s")

# Request a separate temporary GET URL.
get_url = request_presigned_url(
    "GET",
    filename,
    300
)

print("GET authorization: SUCCESS")

started = time.monotonic()

status, downloaded = storage_request(
    "GET",
    get_url
)

download_time = time.monotonic() - started

require(status == 200, f"GET failed: HTTP {status}")

downloaded_hash = hashlib.sha256(
    downloaded
).hexdigest()

size_matches = len(downloaded) == len(payload)
hash_matches = downloaded_hash == original_hash
bytes_match = downloaded == payload

print(f"Direct GET: HTTP {status}")
print(f"Download duration: {download_time:.3f}s")
print(f"Downloaded size: {len(downloaded)} bytes")
print(f"Downloaded SHA-256: {downloaded_hash}")

require(size_matches, "File size mismatch")
require(hash_matches, "SHA-256 mismatch")
require(bytes_match, "Byte comparison failed")

print("File size verification: PASS")
print("SHA-256 verification: PASS")
print("Byte-for-byte comparison: PASS")

print("=== ALL TRANSFER CHECKS PASSED ===")

print(
    f"Administrative cleanup required: "
    f"private-documents/ct05-poc/{filename}"
)
