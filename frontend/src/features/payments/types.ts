/** PaymentResponse du backend (après conversion snake_case -> camelCase). */
export interface Payment {
  id: string
  amount: number
  method: string
  status: string
  transactionId: string
  paidAt: string | null
  /** À ajouter dans PaymentResponse côté backend pour afficher le cours. */
  courseId?: string
}

/** Valeurs acceptées par le backend pour `method` : à adapter à tes moyens de paiement. */
export const PAYMENT_METHODS = [
  { value: "card", label: "Carte bancaire" },
  { value: "mobile_money", label: "Mobile money" },
] as const

/** Le montant et l'utilisateur sont déterminés par le serveur. */
export interface CreatePaymentDto {
  courseId: string
  method: string
}
