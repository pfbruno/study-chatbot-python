"use client"

import { createContext, useContext } from "react"
import type { AuthUser } from "@/lib/api"

export type StudySession = {
  user: AuthUser | null
  checking: boolean
  unavailable: boolean
}
export const StudySessionContext = createContext<StudySession>({ user: null, checking: true, unavailable: false })
export const useStudySession = () => useContext(StudySessionContext)
