// Explicit environment selection. Never fall back to the production API.
const configuredUrl = process.env.NEXT_PUBLIC_API_URL?.trim()

if (!configuredUrl) {
  throw new Error("NEXT_PUBLIC_API_URL must be configured for this environment.")
}

export const API_URL = configuredUrl.replace(/\/+$/, "")
