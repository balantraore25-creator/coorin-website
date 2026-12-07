/** EnrollmentResponse du backend (après conversion snake_case -> camelCase). */
export interface Enrollment {
  id: string
  userId: string
  courseId: string
  status: string
  progress: number // 0 à 100
  completed: boolean
  certificateIssued: boolean
  finalScore?: number | null
  enrollmentDate: string
  completionDate?: string | null
}
