import { apiSlice } from "../../app/api/apiSlice"
import { providesList, providesOne } from "../../app/api/tags"
import type { Certificate } from "./types"

export const certificatesApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    // Route à créer côté backend : l'utilisateur vient du token
    getMyCertificates: builder.query<Certificate[], void>({
      query: () => "/certificates/me",
      providesTags: (result) => providesList(result, "Certificate"),
    }),

    getCertificate: builder.query<Certificate, string>({
      query: (id) => `/certificates/${id}`,
      providesTags: (_res, _err, id) => providesOne("Certificate", id),
    }),
  }),
})

export const { useGetMyCertificatesQuery, useGetCertificateQuery } = certificatesApi
