/** CertificateResponse du backend (après conversion snake_case -> camelCase). */
export interface Certificate {
  id: string
  userId: string
  courseId: string
  certificateNumber: string
  issuedAt: string
}
