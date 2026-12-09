
# ============================================================
# Secure Object Storage Lab
# Hardened Next.js multi-stage container
# Author: Erick Conesa Pérez
# ============================================================

# Stage 1: Dependencies
FROM node:24-alpine AS deps

WORKDIR /app

COPY package.json package-lock.json ./

RUN npm ci --include=dev --no-fund --no-audit


# Stage 2: Application build
FROM node:24-alpine AS builder

WORKDIR /app

ENV NEXT_TELEMETRY_DISABLED=1 \
    NODE_OPTIONS="--max-old-space-size=1024"

COPY --from=deps /app/node_modules ./node_modules

COPY . .

RUN mkdir -p public && npm run build


# Stage 3: Hardened runtime
FROM alpine:3.23 AS runner

LABEL org.opencontainers.image.title="Secure Object Storage Backend" \
      org.opencontainers.image.description="Next.js backend for S3 presigned URLs" \
      org.opencontainers.image.version="1.0.0"

WORKDIR /app

RUN apk add --no-cache nodejs=24.22.3-r0 ca-certificates && \
    addgroup -S -g 1001 nodejs && \
    adduser -S -D -u 1001 -G nodejs nextjs

ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    HOSTNAME=0.0.0.0 \
    PORT=3000

COPY --from=builder --chown=1001:1001 \
    /app/public ./public

COPY --from=builder --chown=1001:1001 \
    /app/.next/standalone ./

COPY --from=builder --chown=1001:1001 \
    /app/.next/static ./.next/static

USER 1001:1001

EXPOSE 3000

CMD ["node", "server.js"]
