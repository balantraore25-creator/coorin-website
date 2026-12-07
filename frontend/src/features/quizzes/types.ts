/** QuizResponse du backend (après conversion snake_case -> camelCase). */
export interface Quiz {
  id: string
  lessonId: string
  title: string
  description: string
  passingScore: number // pourcentage requis
  timeLimit?: number | null // supposé en minutes
  maxAttempts: number
  active: boolean
  createdAt?: string | null
  updatedAt?: string | null
}

/**
 * Version "publique" d'une question : sans correct_answer ni explanation.
 * Le backend doit exposer ce schéma (QuestionPublic) sur /questions/quiz/{id}.
 */
export interface Question {
  id: string
  quizId: string
  question: string
  options: string[]
  points: number
  order: number
  active: boolean
}

/** selectedAnswer = le texte de l'option choisie (comparé à correct_answer côté serveur). */
export interface AnswerDto {
  questionId: string
  selectedAnswer: string
}

export interface SubmitAttemptDto {
  quizId: string
  enrollmentId: string
  answers: AnswerDto[]
}

/** QuizAttemptResponse du backend. */
export interface QuizResult {
  id: string
  score: number
  maxScore: number
  percentage: number
  passed: boolean
  submittedAt: string
}
