// Require an explicit backend origin, including in preview environments.
const configuredApiUrl = process.env.NEXT_PUBLIC_API_URL?.trim()
if (!configuredApiUrl) throw new Error("Set NEXT_PUBLIC_API_URL before starting or building the frontend.")
const apiOrigin = new URL(configuredApiUrl)
const local = ["localhost", "127.0.0.1", "[::1]"].includes(apiOrigin.hostname)
if ((apiOrigin.protocol !== "https:" && !(local && apiOrigin.protocol === "http:")) ||
    apiOrigin.username || apiOrigin.password || apiOrigin.search || apiOrigin.hash ||
    !/^\/*$/.test(apiOrigin.pathname)) {
  throw new Error("NEXT_PUBLIC_API_URL must be an HTTPS API origin (HTTP allowed only locally).")
}

/** @type {import('next').NextConfig} */
const nextConfig = {
  poweredByHeader: false,
  compress: true,

  async redirects() {
    return [
      ...["pricing", "upgrade", "success", "cancel"].map((route) => ({ source: "/" + route, destination: "/dashboard", permanent: false })),
      ...["chat", "conquistas", "desafios", "ranking", "flashcards", "resumos", "estudo"].map((route) => ({ source: "/dashboard/" + route, destination: "/dashboard", permanent: false })),
      { source: "/enem/correcao-com-ia", destination: "/enem/questoes", permanent: false },
    ]
  },

  async headers() {
    return [
      {
        source: "/:all*(svg|jpg|jpeg|png|webp|gif|ico|avif)",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=31536000, immutable",
          },
        ],
      },
      {
        source: "/_next/static/:path*",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=31536000, immutable",
          },
        ],
      },
    ]
  },
  images: {
    unoptimized: true,
  },
}

export default nextConfig
