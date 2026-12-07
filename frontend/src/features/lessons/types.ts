/** LessonResponse du backend (après conversion snake_case -> camelCase). */
export interface Lesson {
  id: string
  moduleId: string
  title: string
  content: string
  videoUrl: string | null
  duration: number // supposée en minutes
  createdAt: string
}

export interface CreateLessonDto {
  moduleId: string
  title: string
  content: string
  videoUrl?: string
  duration: number
}

export interface LessonCompletion {
  success: boolean
  progress: number
  completedLessons: number
  totalLessons: number
}

/** Liste d'un module : titres et durées seulement (contenu réservé aux inscrits). */
export interface LessonSummary {
  id: string
  moduleId: string
  title: string
  duration: number
  createdAt: string
}
