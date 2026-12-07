import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList } from "../../app/api/tags"
import type { QuizResult, SubmitAttemptDto } from "./types"

export const attemptsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    // POST /attempts/{quiz_id}/submit?enrollment_id=...
    // L'utilisateur est identifié par le cookie, jamais par un paramètre.
    submitAttempt: builder.mutation<QuizResult, SubmitAttemptDto>({
      query: ({ quizId, enrollmentId, answers }) => ({
        url: `/attempts/${quizId}/submit`,
        method: "POST",
        params: { enrollment_id: enrollmentId },
        body: { answers },
      }),
      // Réussir un quiz peut faire avancer l'inscription et délivrer un certificat
      invalidatesTags: [
        ...invalidatesList("Enrollment"),
        ...invalidatesList("Certificate"),
      ],
    }),
  }),
})

export const { useSubmitAttemptMutation } = attemptsApi
