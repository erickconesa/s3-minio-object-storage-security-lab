
# ============================================================
# Secure Object Storage Lab
# Cryptographic authorization and expiration validation
# Author: Erick Conesa Pérez
# ============================================================

import time
import uuid
import xml.etree.ElementTree as ET

from datetime import datetime, timezone

from urllib.parse import (
    urlsplit,
    urlunsplit,
    parse_qsl,
    parse_qs,
    urlencode
)

from presign_client import (
    request_presigned_url,
    storage_request
)

filename = f"security-{uuid.uuid4().hex}.txt"

payload = b"Synthetic security validation document\n"

passed = 0


def check(
    label,
    method,
    url,
    expected,
    body=None,
    expected_code=None,
    expected_message=None
):
    global passed

    status, content = storage_request(
        method,
        url,
        body
    )

    if status != expected:
        raise RuntimeError(
            f"{label}: expected {expected}, got {status}"
        )

    if expected_code is not None:
        error = ET.fromstring(content)

        if error.findtext("Code") != expected_code:
            raise RuntimeError(
                f"{label}: unexpected S3 error code"
            )

        if (
            expected_message is not None
            and expected_message not in
            (error.findtext("Message") or "")
        ):
            raise RuntimeError(
                f"{label}: unexpected error message"
            )

    if method == "GET" and expected == 200:
        if content != payload:
            raise RuntimeError(
                f"{label}: unexpected object content"
            )

    passed += 1

    print(f"[PASS] {label}: HTTP {status}")


def replace_query_parameter(url, name, value):
    parsed = urlsplit(url)

    parameters = parse_qsl(
        parsed.query,
        keep_blank_values=True
    )

    modified = [
        (key, value if key == name else old_value)
        for key, old_value in parameters
    ]

    return urlunsplit(
        parsed._replace(query=urlencode(modified))
    )


def expiration_timestamp(url):
    query = parse_qs(urlsplit(url).query)

    signed_at = datetime.strptime(
        query["X-Amz-Date"][0],
        "%Y%m%dT%H%M%SZ"
    ).replace(tzinfo=timezone.utc)

    ttl = int(query["X-Amz-Expires"][0])

    return signed_at.timestamp() + ttl


print("=== CRYPTOGRAPHIC SECURITY VALIDATION ===")

put_url = request_presigned_url(
    "PUT", filename, 300
)

check(
    "Authorized PUT",
    "PUT", put_url, 200, payload
)

get_url = request_presigned_url(
    "GET", filename, 300
)

parsed = urlsplit(get_url)

unsigned_url = urlunsplit(
    parsed._replace(query="")
)

check(
    "Unsigned private GET",
    "GET", unsigned_url, 403,
    expected_code="AccessDenied"
)

check(
    "Unsigned private PUT",
    "PUT", unsigned_url, 403, payload,
    expected_code="AccessDenied"
)

check(
    "Valid signed GET",
    "GET", get_url, 200
)

# Manipulate the cryptographic signature.
signature = parse_qs(
    parsed.query
)["X-Amz-Signature"][0]

replacement = "0" if signature[0] != "0" else "1"

modified_signature = replacement + signature[1:]

tampered_url = replace_query_parameter(
    get_url,
    "X-Amz-Signature",
    modified_signature
)

check(
    "Modified signature",
    "GET", tampered_url, 403,
    expected_code="SignatureDoesNotMatch"
)

# Manipulate the signed object path.
modified_path = urlunsplit(
    parsed._replace(path=parsed.path + ".modified")
)

check(
    "Modified object path",
    "GET", modified_path, 403,
    expected_code="SignatureDoesNotMatch"
)

# Attempt to extend the signed expiration.
modified_expiry = replace_query_parameter(
    get_url,
    "X-Amz-Expires",
    "600"
)

check(
    "Modified expiration",
    "GET", modified_expiry, 403,
    expected_code="SignatureDoesNotMatch"
)

# Attempt to reuse PUT authorization for GET.
check(
    "HTTP method mismatch",
    "GET", put_url, 403,
    expected_code="SignatureDoesNotMatch"
)

print("=== URL EXPIRATION VALIDATION ===")

short_get = request_presigned_url(
    "GET", filename, 10
)

short_put = request_presigned_url(
    "PUT", filename, 10
)

check(
    "GET before expiration",
    "GET", short_get, 200
)

deadline = max(
    expiration_timestamp(short_get),
    expiration_timestamp(short_put)
)

remaining = max(
    0,
    deadline - time.time() + 3
)

time.sleep(remaining)

check(
    "Expired GET authorization",
    "GET", short_get, 403,
    expected_code="AccessDenied",
    expected_message="Request has expired"
)

check(
    "Expired PUT authorization",
    "PUT", short_put, 403, payload,
    expected_code="AccessDenied",
    expected_message="Request has expired"
)

fresh_url = request_presigned_url(
    "GET", filename, 300
)

check(
    "Renewed GET authorization",
    "GET", fresh_url, 200
)

print(f"Successful security checks: {passed}/12")
print("=== ALL SECURITY CHECKS PASSED ===")

print(
    f"Administrative cleanup required: "
    f"private-documents/ct05-poc/{filename}"
)
