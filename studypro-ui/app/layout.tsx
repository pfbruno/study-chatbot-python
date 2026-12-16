import type { Metadata, Viewport } from "next"

import "./globals.css"

const SITE_URL = "https://www.minhaprovacao.com.br"
const SITE_NAME = "MinhAprovação"
const SITE_DESCRIPTION =
  "Plataforma gratuita de estudos para o ENEM. Resolva provas, faça simulados e pratique questões com correção pelo gabarito."

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  applicationName: SITE_NAME,
  title: {
    default: "MinhAprovação — Provas, questões e simulados",
    template: "%s | MinhAprovação",
  },
  description: SITE_DESCRIPTION,
  keywords: [
    "ENEM",
    "simulado ENEM",
    "questões ENEM",
    "provas ENEM",
    "plataforma de estudos",
    "estudar para o ENEM",
    "treino ENEM",
    "revisão ENEM",
    "preparação ENEM",
    "MinhAprovação",
  ],
  authors: [{ name: "MinhAprovação" }],
  creator: "MinhAprovação",
  publisher: "MinhAprovação",
  category: "education",
  generator: "Next.js",
  openGraph: {
    type: "website",
    locale: "pt_BR",
    url: SITE_URL,
    siteName: SITE_NAME,
    title: "MinhAprovação — Entenda seus erros e estude com direção",
    description:
      "Resolva provas, faça simulados e acompanhe seu desempenho.",
    images: [
      {
        url: "/logo.png",
        width: 1200,
        height: 630,
        alt: "MinhAprovação — Plataforma gratuita de estudos para o ENEM",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "MinhAprovação — Provas, questões e simulados",
    description: SITE_DESCRIPTION,
    images: ["/logo.png"],
  },
  icons: {
    icon: [
      {
        url: "/icon.png",
        type: "image/png",
      },
    ],
    shortcut: "/icon.png",
    apple: "/icon.png",
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-image-preview": "large",
      "max-snippet": -1,
      "max-video-preview": -1,
    },
  },
}

export const viewport: Viewport = {
  themeColor: "#050b16",
  colorScheme: "dark",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
}

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="pt-BR" className="dark" suppressHydrationWarning>
      <body className="min-h-screen bg-background text-foreground antialiased">
        {children}
      </body>
    </html>
  )
}
