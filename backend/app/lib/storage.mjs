
// ============================================================
// Secure S3-Compatible Object Storage Lab
// Presigned URL generation module
// Author: Erick Conesa Pérez
// ============================================================

import { readFileSync } from "node:fs";

import {
  S3Client,
  GetObjectCommand,
  PutObjectCommand
} from "@aws-sdk/client-s3";

import { getSignedUrl } from "@aws-sdk/s3-request-presigner";

const BUCKET = "private-documents";
const PREFIX = "ct05-poc/";
const MAX_EXPIRY = 300;

let s3Client;

// Load credentials exclusively from runtime secret files.
function getS3Client() {
  if (s3Client) {
    return s3Client;
  }

  const accessKeyId = readFileSync(
    "/run/secrets/s3_access",
    "utf8"
  ).trim();

  const secretAccessKey = readFileSync(
    "/run/secrets/s3_secret",
    "utf8"
  ).trim();

  if (
    accessKeyId !== "documents-svc" ||
    !/^[a-f0-9]{40}$/.test(secretAccessKey)
  ) {
    throw new Error("Invalid storage credentials");
  }

  s3Client = new S3Client({
    endpoint: "http://secure-minio:9000",
    region: "us-east-1",
    forcePathStyle: true,

    credentials: {
      accessKeyId,
      secretAccessKey
    },

    requestChecksumCalculation: "WHEN_REQUIRED",
    responseChecksumValidation: "WHEN_REQUIRED"
  });

  return s3Client;
}

// Restrict operations, object names and expiration times.
export function validatePresignInput(
  method,
  filename,
  expiresIn = MAX_EXPIRY
) {
  if (!["GET", "PUT"].includes(method)) {
    throw new TypeError("Unsupported operation");
  }

  if (
    typeof filename !== "string" ||
    !/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/.test(filename) ||
    filename.includes("..")
  ) {
    throw new TypeError("Invalid filename");
  }

  if (
    !Number.isInteger(expiresIn) ||
    expiresIn < 1 ||
    expiresIn > MAX_EXPIRY
  ) {
    throw new TypeError("Invalid expiration");
  }

  return {
    method,
    bucket: BUCKET,
    key: `${PREFIX}${filename}`,
    expiresIn
  };
}

// Generate a temporary cryptographically signed URL.
export async function createPresignedUrl(
  method,
  filename,
  expiresIn = MAX_EXPIRY
) {
  const validated = validatePresignInput(
    method,
    filename,
    expiresIn
  );

  const parameters = {
    Bucket: validated.bucket,
    Key: validated.key
  };

  const command =
    validated.method === "PUT"
      ? new PutObjectCommand(parameters)
      : new GetObjectCommand(parameters);

  const url = await getSignedUrl(
    getS3Client(),
    command,
    {
      expiresIn: validated.expiresIn
    }
  );

  return {
    ...validated,
    url
  };
}
