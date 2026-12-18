/**
 * Next.js config.
 *
 * The Python FastAPI app stays as the JSON API (RAG / minds / qa / Stripe /
 * auth). In dev we proxy /api/* to it so the browser talks same-origin and we
 * avoid CORS. Set API_BASE to point at a running FastAPI (default :8000).
 *
 * In production the same rewrite lets the Next app and the Python API live
 * behind one origin (configured at cutover in vercel.json); nothing here
 * couples us to a specific host.
 */
// Local default matches the `feynman-backend` launch config (port 8001) and
// uses 127.0.0.1 (not "localhost") so Node doesn't resolve to IPv6 ::1 while
// uvicorn binds IPv4 → ECONNREFUSED. Override with API_BASE in other envs.
const API_BASE =
  process.env.API_BASE || process.env.NEXT_PUBLIC_API_BASE || "http://127.0.0.1:8001";

const INDEXNOW_KEY =
  (process.env.INDEXNOW_KEY || "feynman-indexnow-2026-05-26-7f3a").trim().toLowerCase();

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  reactStrictMode: true,
  async redirects() {
    // The feature shipped briefly at /debate(s) before being renamed to
    // /symposium(s). Those URLs were in one sitemap render, so 301 them so any
    // early crawl consolidates onto the new path instead of 404-ing.
    return [
      { source: "/debate/:slug", destination: "/symposium/:slug", permanent: true },
      { source: "/debates", destination: "/symposiums", permanent: true },
    ];
  },
  async rewrites() {
    // Proxy /api/* + SEO/OG/share endpoints to the FastAPI backend so the app
    // works behind a single origin both in local dev and in containerized
    // deployments (Azure Container Apps / Front Door, Docker, etc.).
    return [
      { source: "/api/:path*", destination: `${API_BASE}/api/:path*` },
      { source: "/sitemap.xml", destination: `${API_BASE}/sitemap.xml` },
      { source: "/sitemap", destination: `${API_BASE}/sitemap` },
      { source: "/robots.txt", destination: `${API_BASE}/robots.txt` },
      { source: "/llms.txt", destination: `${API_BASE}/llms.txt` },
      { source: "/llms-full.txt", destination: `${API_BASE}/llms-full.txt` },
      { source: `/${INDEXNOW_KEY}.txt`, destination: `${API_BASE}/${INDEXNOW_KEY}.txt` },
      { source: "/book/:id/og.png", destination: `${API_BASE}/book/:id/og.png` },
      { source: "/mind/:id/og.png", destination: `${API_BASE}/mind/:id/og.png` },
      { source: "/share/:path*", destination: `${API_BASE}/share/:path*` },
    ];
  },
};

export default nextConfig;
