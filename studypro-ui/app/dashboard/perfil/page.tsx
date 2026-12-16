"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { useStudySession } from "@/lib/study-session"
import { clearAuthSession } from "@/lib/auth-session"
import { AUTH_TOKEN_KEY, fetchWithTimeout } from "@/lib/api"

const API_URL = process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "https://study-chatbot-python.onrender.com"

export default function ProfilePage() {
  const { user } = useStudySession()
  const router = useRouter()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState("")
  if (!user) return null

  async function logout() {
    setBusy(true)
    setError("")
    try {
      const token = localStorage.getItem(AUTH_TOKEN_KEY)
      if (token) {
        const response = await fetchWithTimeout(API_URL + "/auth/logout", { method: "POST", headers: { Authorization: "Bearer " + token } })
        if (!response.ok && response.status !== 401) throw new Error("Não foi possível encerrar a sessão no servidor.")
      }
      clearAuthSession()
      router.replace("/dashboard")
    } catch {
      setError("Não foi possível encerrar a sessão. Tente novamente.")
    } finally { setBusy(false) }
  }

  return (
    <section className="mx-auto max-w-2xl space-y-5 rounded-3xl border border-white/10 bg-[#071225] p-6">
      <h1 className="text-2xl font-bold">Meu perfil</h1>
      <dl className="space-y-4">
        <div><dt className="text-sm text-slate-400">Nome</dt><dd className="mt-1 break-words">{user.name}</dd></div>
        <div><dt className="text-sm text-slate-400">E-mail</dt><dd className="mt-1 break-words">{user.email}</dd></div>
        <div><dt className="text-sm text-slate-400">Situação</dt><dd className="mt-1">{user.is_active ? "Conta ativa" : "Conta inativa"}</dd></div>
      </dl>
      {error && <p role="alert" className="text-sm text-red-300">{error}</p>}
      <button type="button" disabled={busy} onClick={logout} className="rounded-xl border border-white/15 px-4 py-2 text-sm disabled:opacity-50">{busy ? "Saindo..." : "Sair da conta"}</button>
    </section>
  )
}
