/** @type {import('next').NextConfig} */

// The FastAPI backend runs inside the same sandbox. Browser code uses the
// relative path /api/*; Next.js rewrites proxy it to the backend so the app
// works in hosted previews where the browser cannot reach localhost:8000.
const BACKEND = process.env.BACKEND_URL || "http://127.0.0.1:8000";

const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      { source: "/api/:path*", destination: `${BACKEND}/api/:path*` },
      { source: "/docs", destination: `${BACKEND}/docs` },
      { source: "/openapi.json", destination: `${BACKEND}/openapi.json` },
    ];
  },
};

export default nextConfig;
