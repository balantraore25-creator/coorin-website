export interface ValidationDetail {
  msg: string
  loc: (string | number)[]
}

/** FastAPI renvoie `detail` : une chaîne, ou une liste pour les erreurs 422. */
export interface ApiErrorBody {
  detail?: string | ValidationDetail[]
  message?: string
}
