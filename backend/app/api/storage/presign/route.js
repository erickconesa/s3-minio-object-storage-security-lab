
// ============================================================
// Secure S3-Compatible Object Storage Lab
// Protected presigned URL API endpoint
// Author: Erick Conesa Pérez
// ============================================================

import { readFileSync } from "node:fs";
import { timingSafeEqual } from "node:crypto";

import {
  createPresignedUrl,
  validatePresignInput
} from "../../../lib/storage.mjs";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const MAX_BODY_BYTES = 2048;

const RESPONSE_HEADERS = {
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff"
};

function jsonResponse(data, status = 200) {
  return Response.json(data, {
    status,
    headers: RESPONSE_HEADERS
  });
}

// Validate the laboratory authorization token.
function isAuthorized(request) {
  const authorization =
    request.headers.get("authorization") || "";

  const match = /^Bearer ([a-f0-9]{64})$/.exec(
    authorization
  );

  if (!match) {
    return false;
  }

  const expectedToken = readFileSync(
    "/run/secrets/presign_token",
    "utf8"
  ).trim();

  if (!/^[a-f0-9]{64}$/.test(expectedToken)) {
    throw new Error("Invalid server configuration");
  }

  return timingSafeEqual(
    Buffer.from(match[1], "utf8"),
    Buffer.from(expectedToken, "utf8")
  );
}

// Limit request size before JSON parsing.
async function readLimitedBody(request) {
  if (!request.body) {
    throw new SyntaxError("Missing request body");
  }

  const reader = request.body.getReader();
  const chunks = [];

  let totalBytes = 0;

  try {
    while (true) {
      const { done, value } = await reader.read();

      if (done) {
        break;
      }

      totalBytes += value.byteLength;

      if (totalBytes > MAX_BODY_BYTES) {
        await reader.cancel();
        throw new RangeError("Payload too large");
      }

      chunks.push(Buffer.from(value));
    }
  } finally {
    reader.releaseLock();
  }

  return JSON.parse(
    Buffer.concat(chunks).toString("utf8")
  );
}

export async function POST(request) {
  try {
    if (!isAuthorized(request)) {
      return jsonResponse(
        { error: "Unauthorized" },
        401
      );
    }

    const contentType = (
      request.headers.get("content-type") || ""
    )
      .split(";")[0]
      .trim()
      .toLowerCase();

    if (contentType !== "application/json") {
      return jsonResponse(
        { error: "Unsupported media type" },
        415
      );
    }

    let body;

    try {
      body = await readLimitedBody(request);
    } catch (error) {
      if (error instanceof RangeError) {
        return jsonResponse(
          { error: "Payload too large" },
          413
        );
      }

      return jsonResponse(
        { error: "Invalid JSON" },
        400
      );
    }

    const allowedFields = [
      "method",
      "filename",
      "expiresIn"
    ];

    if (
      !body ||
      typeof body !== "object" ||
      Array.isArray(body) ||
      Object.keys(body).some(
        (key) => !allowedFields.includes(key)
      )
    ) {
      return jsonResponse(
        { error: "Invalid request" },
        400
      );
    }

    let validated;

    try {
      validated = validatePresignInput(
        body.method,
        body.filename,
        body.expiresIn
      );
    } catch {
      return jsonResponse(
        { error: "Invalid request parameters" },
        400
      );
    }

    const result = await createPresignedUrl(
      validated.method,
      body.filename,
      validated.expiresIn
    );

    return jsonResponse(result);
  } catch {
    // Never return credentials, tokens or internal errors.
    return jsonResponse(
      { error: "Internal server error" },
      500
    );
  }
}
