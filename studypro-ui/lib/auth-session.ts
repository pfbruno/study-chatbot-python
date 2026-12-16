import { AUTH_TOKEN_KEY, AUTH_USER_KEY } from "@/lib/api"

export const AUTH_SESSION_CHANGED_EVENT = "studypro:auth-session-changed"

export function clearAuthSession() {
  if (typeof window === "undefined") return

  localStorage.removeItem(AUTH_TOKEN_KEY)
  localStorage.removeItem(AUTH_USER_KEY)
  window.dispatchEvent(new Event(AUTH_SESSION_CHANGED_EVENT))
}

export function redirectToLoginAfterSessionEnded() {
  if (typeof window === "undefined") return

  clearAuthSession()

  const currentPath =
    window.location.pathname + window.location.search + window.location.hash

  const redirect = encodeURIComponent(currentPath || "/dashboard")

  // Public study pages remain accessible after an expired session.
  if (/^\/dashboard\/(perfil|analytics)(\/|$)/.test(window.location.pathname)) {
    window.location.href = `/login?session=ended&redirect=${redirect}`
  }
}

export function isInvalidSessionStatus(status: number) {
  return status === 401
}
