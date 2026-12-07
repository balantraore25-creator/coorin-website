import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList, providesList } from "../../app/api/tags"
import type { Enrollment } from "./types"

export const enrollmentsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    // Route à créer côté backend : l'utilisateur vient du token
    getMyEnrollments: builder.query<Enrollment[], void>({
      query: () => "/enrollments/me",
      providesTags: (result) => providesList(result, "Enrollment"),
    }),

    // Le corps ne contient que courseId : userId est pris dans le token par le backend
    enroll: builder.mutation<Enrollment, { courseId: string }>({
      query: (body) => ({ url: "/enrollments/", method: "POST", body }),
      invalidatesTags: invalidatesList("Enrollment"),
    }),

    cancelEnrollment: builder.mutation<void, string>({
      query: (id) => ({ url: `/enrollments/${id}`, method: "DELETE" }),
      invalidatesTags: invalidatesList("Enrollment"),
    }),
  }),
})

export const {
  useGetMyEnrollmentsQuery,
  useEnrollMutation,
  useCancelEnrollmentMutation,
} = enrollmentsApi
