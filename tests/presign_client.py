
# ============================================================
# Secure Object Storage Lab
# Presigned URL HTTP client
# Author: Erick Conesa Pérez
# ============================================================

import json
import http.client

from pathlib import Path
from urllib.parse import urlsplit, parse_qs

BACKEND_HOST = "secure-nextjs"
BACKEND_PORT = 3000
PRESIGN_PATH = "/nextjs/api/storage/presign"

STORAGE_HOST = "secure-minio:9000"
BUCKET = "private-documents"
PREFIX = "ct05-poc/"

TOKEN_FILE = Path("/run/secrets/presign_token")


def request_presigned_url(method, filename, expires_in=300):
    """Request temporary authorization from the backend."""

    token = TOKEN_FILE.read_text().strip()

    payload = json.dumps({
        "method": method,
        "filename": filename,
        "expiresIn": expires_in
    }).encode("utf-8")

    connection = http.client.HTTPConnection(
        BACKEND_HOST,
        BACKEND_PORT,
        timeout=10
    )

    try:
        connection.request(
            "POST",
            PRESIGN_PATH,
            body=payload,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )

        response = connection.getresponse()

        status = response.status
        body = response.read(65536)

        if status != 200:
            raise RuntimeError(
                f"Presign request failed: HTTP {status}"
            )

        result = json.loads(body)

    finally:
        connection.close()

    url = result["url"]
    parsed = urlsplit(url)
    query = parse_qs(parsed.query)

    expected_key = f"{PREFIX}{filename}"

    if (
        parsed.scheme != "http"
        or parsed.netloc != STORAGE_HOST
        or parsed.path != f"/{BUCKET}/{expected_key}"
        or result["method"] != method
        or result["bucket"] != BUCKET
        or result["key"] != expected_key
        or result["expiresIn"] != expires_in
        or query.get("X-Amz-Algorithm")
        != ["AWS4-HMAC-SHA256"]
        or query.get("X-Amz-Expires")
        != [str(expires_in)]
        or not query.get("X-Amz-Signature")
    ):
        raise RuntimeError("Invalid presigned URL metadata")

    return url


def storage_request(method, url, payload=None):
    """Perform a direct S3 transfer without S3 credentials."""

    parsed = urlsplit(url)

    if (
        parsed.scheme != "http"
        or parsed.netloc != STORAGE_HOST
    ):
        raise ValueError("Unexpected storage endpoint")

    connection = http.client.HTTPConnection(
        parsed.hostname,
        parsed.port,
        timeout=10
    )

    target = parsed.path

    if parsed.query:
        target += f"?{parsed.query}"

    headers = {}

    if payload is not None:
        headers["Content-Type"] = "application/octet-stream"
        headers["Content-Length"] = str(len(payload))

    try:
        connection.request(
            method,
            target,
            body=payload,
            headers=headers
        )

        response = connection.getresponse()

        return response.status, response.read(2097153)

    finally:
        connection.close()
