
// ============================================================
// Secure Object Storage Lab
// Next.js production configuration
// Author: Erick Conesa Pérez
// ============================================================

const nextConfig = {
  output: "standalone",

  basePath: "/nextjs",

  poweredByHeader: false,

  reactStrictMode: true,

  images: {
    unoptimized: true
  },

  outputFileTracingExcludes: {
    "/*": [
      "node_modules/sharp/**/*",
      "node_modules/@img/**/*"
    ]
  },

  experimental: {
    cpus: 2
  }
};

export default nextConfig;
