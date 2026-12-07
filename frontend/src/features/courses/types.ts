/** CourseResponse du backend (après conversion snake_case -> camelCase). */
export interface Course {
  id: string
  title: string
  description: string
  category: string
  price: number
  instructorId: string
  active: boolean
  createdAt: string
}

/** instructorId est ajouté par le serveur à partir du token. */
export interface CreateCourseDto {
  title: string
  description: string
  category: string
  price: number
}

export type UpdateCourseDto = Partial<CreateCourseDto> & Pick<Course, "id">
