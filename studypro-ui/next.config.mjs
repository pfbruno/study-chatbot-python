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
  typescript: {
    ignoreBuildErrors: true,
  },
  images: {
    unoptimized: true,
  },
}

export default nextConfig
