"use client"
import { useAnalyticsOverview } from "@/hooks/use-analytics-overview"

export default function AnalyticsPage() {
  const { data, loading, error } = useAnalyticsOverview()
  if (loading) return <p role="status">Carregando desempenho...</p>
  if (error || !data) return <p role="alert" className="text-slate-300">{error || "Não foi possível carregar seu desempenho."}</p>
  const stats = data.overallStats
  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <h1 className="text-2xl font-bold">Meu desempenho</h1>
      <p className="text-sm text-slate-300">Resultados das tentativas registradas pelo servidor.</p>
      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[
          ["Questões registradas", stats.totalQuestions],
          ["Sessões registradas", stats.totalSessions],
          ["Aproveitamento médio", stats.totalSessions ? stats.avgAccuracy + "%" : "—"],
          ["Acertos registrados", stats.totalCorrect ?? "—"],
        ].map(([label, value]) => (
          <article key={label} className="rounded-2xl border border-white/10 bg-[#071225] p-4">
            <p className="text-sm text-slate-300">{label}</p>
            <p className="mt-2 text-2xl font-semibold">{value}</p>
          </article>
        ))}
      </section>
      <section className="space-y-4 rounded-3xl border border-white/10 p-5">
        <h2 className="text-lg font-semibold">Desempenho por disciplina</h2>
        {data.subjectAccuracy.length === 0 ? <p className="text-sm text-slate-400">Nenhum resultado registrado ainda.</p> : data.subjectAccuracy.map((item) => (
          <div key={item.subject}>
            <div className="flex justify-between gap-3 text-sm"><span>{item.subject}</span><span>{item.acerto}%</span></div>
            <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/10"><div className="h-full bg-blue-500" style={{ width: Math.min(100, Math.max(0, item.acerto)) + "%" }} /></div>
          </div>
        ))}
      </section>
      <section className="space-y-3 rounded-3xl border border-white/10 p-5">
        <h2 className="text-lg font-semibold">Histórico recente</h2>
        {data.simuladoHistory.length === 0 ? <p className="text-sm text-slate-400">Nenhuma tentativa registrada.</p> : data.simuladoHistory.map((item) => (
          <div key={item.id} className="flex flex-wrap justify-between gap-2 border-b border-white/10 py-2 text-sm"><span>{item.name} · {item.date}</span><span>{item.score}%</span></div>
        ))}
      </section>
    </div>
  )
}
