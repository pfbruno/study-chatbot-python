"use client"

import Link from "next/link"
import { useEffect, useState } from "react"
import { usePathname } from "next/navigation"
import { AUTH_TOKEN_KEY, AUTH_USER_KEY, getMe, type AuthUser } from "@/lib/api"
import { AUTH_SESSION_CHANGED_EVENT } from "@/lib/auth-session"
import { StudySessionContext } from "@/lib/study-session"
import { AppSidebar } from "@/components/dashboard/sidebar"
import { DashboardTopbar } from "@/components/dashboard/dashboard-topbar"

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const [user, setUser] = useState<AuthUser | null>(null)
  const [checking, setChecking] = useState(true)
  const [unavailable, setUnavailable] = useState(false)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    let active = true
    let generation = 0
    async function validate() {
      const current = ++generation
      const token = localStorage.getItem(AUTH_TOKEN_KEY)
      setUser(null)
      setUnavailable(false)
      if (!token) {
        setChecking(false)
        return
      }
      setChecking(true)
      try {
        const data = await getMe(token)
        if (active && current === generation && localStorage.getItem(AUTH_TOKEN_KEY) === token) {
          localStorage.setItem(AUTH_USER_KEY, JSON.stringify(data.user))
          setUser(data.user)
        }
      } catch {
        if (active && current === generation && localStorage.getItem(AUTH_TOKEN_KEY) === token) {
          setUnavailable(true)
        }
      } finally {
        if (active && current === generation) setChecking(false)
      }
    }
    function onStorage(event: StorageEvent) {
      if (event.key === AUTH_TOKEN_KEY || event.key === null) void validate()
    }
    void validate()
    window.addEventListener(AUTH_SESSION_CHANGED_EVENT, validate)
    window.addEventListener("storage", onStorage)
    return () => {
      active = false
      window.removeEventListener(AUTH_SESSION_CHANGED_EVENT, validate)
      window.removeEventListener("storage", onStorage)
    }
  }, [attempt])

  const privatePage = ["/dashboard/perfil", "/dashboard/analytics"].some(
    (route) => pathname === route || pathname.startsWith(route + "/")
  )

  return (
    <StudySessionContext.Provider value={{ user, checking, unavailable }}>
      <div className="flex h-dvh w-full overflow-hidden bg-background text-foreground">
        <AppSidebar showMobileTrigger={false} />
        <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
          <DashboardTopbar user={user} checking={checking} mobileSidebar={<AppSidebar showDesktopSidebar={false} />} />
          <main className="min-h-0 flex-1 overflow-y-auto overflow-x-hidden px-3 py-4 sm:px-6 sm:py-6 lg:px-8">
            {privatePage && !user ? (
              <section className="mx-auto max-w-xl rounded-3xl border border-white/10 bg-[#071225] p-6">
                <h1 className="text-xl font-semibold">{checking ? "Verificando sua conta" : unavailable ? "Não foi possível verificar sua conta" : "Entre para acessar sua conta"}</h1>
                <p className="mt-3 text-sm text-slate-300">Você pode continuar estudando sem cadastro. O perfil e o desempenho individual precisam de uma conta.</p>
                <div className="mt-5 flex flex-wrap gap-3">
                  {!checking && unavailable && <button onClick={() => setAttempt((value) => value + 1)} className="rounded-xl bg-blue-600 px-4 py-2 text-white">Tentar novamente</button>}
                  {!checking && !unavailable && <Link href={"/login?redirect=" + encodeURIComponent(pathname)} className="rounded-xl bg-blue-600 px-4 py-2 text-white">Entrar</Link>}
                  {!checking && !unavailable && <Link href="/register" className="rounded-xl border border-white/15 px-4 py-2">Criar conta</Link>}
                  <Link href="/dashboard" className="rounded-xl border border-white/15 px-4 py-2">Continuar estudando</Link>
                </div>
              </section>
            ) : children}
          </main>
        </div>
      </div>
    </StudySessionContext.Provider>
  )
}
