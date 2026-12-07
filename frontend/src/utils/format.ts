/** Devise utilisée quand l'API ne renvoie pas de champ `currency`. */
export const DEFAULT_CURRENCY = "EUR"

export const formatPrice = (
  amount: number,
  currency: string = DEFAULT_CURRENCY
): string => {
  if (amount === 0) return "Gratuit"
  return new Intl.NumberFormat("fr-FR", { style: "currency", currency }).format(
    amount
  )
}

export const formatDate = (iso: string): string =>
  iso ? new Intl.DateTimeFormat("fr-FR", { dateStyle: "long" }).format(new Date(iso)) : ""
