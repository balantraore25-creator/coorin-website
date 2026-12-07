import type { FetchBaseQueryError } from "@reduxjs/toolkit/query"
import type { SerializedError } from "@reduxjs/toolkit"
import type { ApiErrorBody } from "./types"

export const getErrorMessage = (
  error: FetchBaseQueryError | SerializedError | undefined
): string => {
  if (!error) return ""

  if ("status" in error) {
    const data = error.data as ApiErrorBody | undefined
    if (typeof data?.detail === "string") return data.detail
    if (Array.isArray(data?.detail)) {
      return data.detail.map((d) => d.msg).join(", ")
    }
    return data?.message ?? `Erreur ${error.status}`
  }

  return error.message ?? "Erreur inconnue"
}
