import type { MetadataRoute } from "next"

export default function robots(): MetadataRoute.Robots {
  const siteUrl = "https://www.minhaprovacao.com.br"

  return {
    rules: [
      {
        userAgent: "*",
        allow: [
          "/",
          "/enem",
          "/enem/simulados",
          "/enem/provas",
          "/enem/questoes",
        ],
        disallow: [
          "/dashboard/perfil",
          "/dashboard/analytics",
          "/login",
          "/register",
          "/success",
          "/verify-email",
          "/api",
        ],
      },
    ],
    sitemap: `${siteUrl}/sitemap.xml`,
    host: siteUrl,
  }
}
