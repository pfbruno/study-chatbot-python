import { BarChart3, BookOpen, GraduationCap, LayoutDashboard, Target, UserRound } from "lucide-react"

export const studyNavigation = [
  { label: "Início", href: "/dashboard", icon: LayoutDashboard, description: "Escolha sua atividade." },
  { label: "Provas", href: "/dashboard/provas", icon: GraduationCap, description: "Consulte e resolva provas anteriores." },
  { label: "Questões", href: "/dashboard/treinar", icon: Target, description: "Pratique questões por área de conhecimento." },
  { label: "Simulados", href: "/dashboard/simulados", icon: BookOpen, description: "Monte e resolva simulados." },
  { label: "Desempenho", href: "/dashboard/analytics", icon: BarChart3, description: "Acompanhe seus resultados com uma conta." },
  { label: "Perfil", href: "/dashboard/perfil", icon: UserRound, description: "Consulte os dados da sua conta." },
]
