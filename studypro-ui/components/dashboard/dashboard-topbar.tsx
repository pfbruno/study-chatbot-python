"use client"
import Link from "next/link"
import type { ReactNode } from "react"
import type { AuthUser } from "@/lib/api"

export function DashboardTopbar({ user, checking, mobileSidebar }: { user: AuthUser | null; checking: boolean; mobileSidebar?: ReactNode }) {
  return (
    <header className="w-full border-b border-white/10 bg-slate-950/65">
      <div className="flex min-h-16 items-center gap-3 px-3 py-3 sm:px-6 lg:px-8">
        <div className="lg:hidden">{mobileSidebar}</div>
        <Link href="/dashboard" className="min-w-0 truncate text-sm font-semibold sm:text-base lg:hidden">MinhAprovação</Link>
        <div className="ml-auto flex items-center gap-2">
          {checking ? <span className="text-xs text-slate-400">Verificando sessão...</span> : user ? (
            <Link href="/dashboard/perfil" className="max-w-[180px] truncate rounded-xl border border-white/10 px-3 py-2 text-sm">{user.name}</Link>
          ) : (
            <>
              <Link href="/login" className="rounded-xl px-3 py-2 text-sm text-slate-200 hover:bg-white/5">Entrar</Link>
              <Link href="/register" className="rounded-xl bg-blue-600 px-3 py-2 text-sm font-medium text-white">Criar conta</Link>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
