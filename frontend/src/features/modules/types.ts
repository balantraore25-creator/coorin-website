/** ModuleResponse du backend (après conversion snake_case -> camelCase). */
export interface CourseModule {
  id: string
  title: string
  description: string
  courseId: string
  order: number
  active: boolean
  createdAt?: string | null
  updatedAt?: string | null
}

export interface CreateModuleDto {
  courseId: string
  title: string
  description: string
  order: number
}
