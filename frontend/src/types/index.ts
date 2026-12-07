export type Role = "student" | "instructor" | "admin"

/** Utilisateur renvoyé par /auth/me, /auth/login et /users/ (SessionUserSchema / UserResponse). */
export interface User {
  id: string
  username: string
  email: string
  role: Role
  roles: string[]
  active: boolean
  isVerified?: boolean
  createdAt?: string | null
  updatedAt?: string | null
}
