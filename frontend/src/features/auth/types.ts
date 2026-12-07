export interface LoginDto {
  email: string
  password: string
}

/** Le rôle n'est jamais envoyé : le serveur impose "student". */
export interface RegisterDto {
  username: string
  email: string
  password: string
}

export interface RegisterResponse {
  success: boolean
  message: string
  userId?: string | null
}
