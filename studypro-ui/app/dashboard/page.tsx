"use client"
import Link from "next/link"
import { ArrowRight } from "lucide-react"
import { studyNavigation } from "@/lib/study-navigation"
import { useStudySession } from "@/lib/study-session"

export default function DashboardPage() {
  const { user } = useStudySession()
  return (
    <div className="mx-auto max-w-5xl space-y-7">
      <section>
        <h1 className="text-2xl font-bold tracking-tight sm:text-3xl">{user ? "Olá, " + user.name.split(" ")[0] : "Comece a estudar"}</h1>
        <p className="mt-2 text-slate-300">Escolha uma atividade e pratique no seu ritmo.</p>
      </section>
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-label="Ferramentas de estudo">
        {studyNavigation.filter((item) => !["/dashboard", "/dashboard/perfil"].includes(item.href)).map((item) => {
          const Icon = item.icon
          return (
            <Link key={item.href} href={item.href} className="group flex flex-col gap-4 rounded-3xl border border-white/10 bg-[#071225] p-5 transition hover:border-blue-400/50 focus-visible:outline-2 focus-visible:outline-blue-400">
              <Icon className="size-7 text-blue-400" />
              <div><h2 className="text-lg font-semibold">{item.label}</h2><p className="mt-2 text-sm text-slate-300">{item.description}</p></div>
              <span className="mt-auto inline-flex items-center gap-2 text-sm font-medium text-blue-300">Acessar <ArrowRight className="size-4" /></span>
            </Link>
          )
        })}
      </section>
      {!user && <section className="rounded-3xl border border-white/10 p-5">
        <h2 className="text-lg font-semibold">Sua conta é opcional</h2>
        <p className="mt-2 text-sm text-slate-300">Estude gratuitamente ou crie uma conta para acompanhar o desempenho registrado.</p>
        <Link href="/register" className="mt-4 inline-flex rounded-xl bg-blue-600 px-4 py-2 text-sm font-medium text-white">Criar conta</Link>
      </section>}
    </div>
  )
}
