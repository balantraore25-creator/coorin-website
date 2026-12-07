import {
  createApi,
  fetchBaseQuery,
  type BaseQueryFn,
  type FetchArgs,
  type FetchBaseQueryError,
} from "@reduxjs/toolkit/query/react"
import { Mutex } from "async-mutex"
import { sessionExpired } from "./actions"
import { camelizeKeys, snakeizeKeys } from "./case"
import { TAG_TYPES } from "./tags"

const rawBaseQuery = fetchBaseQuery({
  baseUrl: import.meta.env.VITE_API_BASE ?? "/api",
  credentials: "include",
})

// Routes pour lesquelles un 401 est normal (mauvais identifiants, etc.)
const NO_REAUTH_URLS = ["/auth/login", "/auth/register"]

const mutex = new Mutex()

/** camelCase (frontend) -> snake_case (backend) pour le corps des requêtes */
const toBackendRequest = (args: string | FetchArgs): string | FetchArgs => {
  if (typeof args === "string" || args.body === undefined) return args
  if (args.body instanceof FormData) return args
  return { ...args, body: snakeizeKeys(args.body) }
}

const baseQueryWithReauth: BaseQueryFn<
  string | FetchArgs,
  unknown,
  FetchBaseQueryError
> = async (args, api, extraOptions) => {
  // Attend la fin d'un refresh en cours avant d'envoyer la requête
  await mutex.waitForUnlock()

  const request = toBackendRequest(args)
  let result = await rawBaseQuery(request, api, extraOptions)

  const url = typeof args === "string" ? args : args.url
  const canReauth = !NO_REAUTH_URLS.includes(url)

  if (result.error?.status === 401 && canReauth) {
    if (!mutex.isLocked()) {
      const release = await mutex.acquire()
      try {
        const refresh = await rawBaseQuery(
          { url: "/auth/refresh", method: "POST" },
          api,
          extraOptions
        )
        if (!refresh.error) {
          // Session renouvelée : on rejoue la requête initiale
          result = await rawBaseQuery(request, api, extraOptions)
        } else {
          api.dispatch(sessionExpired())
        }
      } finally {
        release()
      }
    } else {
      // Un autre appel rafraîchit déjà la session : on attend puis on rejoue
      await mutex.waitForUnlock()
      result = await rawBaseQuery(request, api, extraOptions)
    }
  }

  // Les erreurs gardent leur forme d'origine (champ `detail` de FastAPI)
  if (result.error) return result

  // snake_case / _id (backend) -> camelCase / id (frontend)
  return { ...result, data: camelizeKeys(result.data) }
}

export const apiSlice = createApi({
  reducerPath: "api",
  baseQuery: baseQueryWithReauth,
  tagTypes: TAG_TYPES,
  keepUnusedDataFor: 60,
  refetchOnReconnect: true,
  endpoints: () => ({}),
})
