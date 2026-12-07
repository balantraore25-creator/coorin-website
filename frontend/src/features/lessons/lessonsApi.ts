import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList, providesList, providesOne } from "../../app/api/tags"
import type { CreateLessonDto, Lesson, LessonCompletion, LessonSummary } from "./types"

// Le backend n'expose pas de modification de leçon : seulement create, get, delete.
export const lessonsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    getLessonsByModule: builder.query<LessonSummary[], string>({
      query: (moduleId) => `/lessons/module/${moduleId}`,
      providesTags: (result) => providesList(result, "Lesson"),
    }),

    getLesson: builder.query<Lesson, string>({
      query: (id) => `/lessons/${id}`,
      providesTags: (_res, _err, id) => providesOne("Lesson", id),
    }),

    createLesson: builder.mutation<Lesson, CreateLessonDto>({
      query: (body) => ({ url: "/lessons/", method: "POST", body }),
      invalidatesTags: invalidatesList("Lesson"),
    }),

    // Fait avancer la progression de l'inscription (calculée par le serveur)
    completeLesson: builder.mutation<LessonCompletion, string>({
      query: (lessonId) => ({
        url: `/progress/lessons/${lessonId}/complete`,
        method: "POST",
      }),
      invalidatesTags: invalidatesList("Enrollment"),
    }),

    deleteLesson: builder.mutation<void, string>({
      query: (id) => ({ url: `/lessons/${id}`, method: "DELETE" }),
      invalidatesTags: (_res, _err, id) => [
        ...providesOne("Lesson", id),
        ...invalidatesList("Lesson"),
      ],
    }),
  }),
})

export const {
  useGetLessonsByModuleQuery,
  useGetLessonQuery,
  useCompleteLessonMutation,
  useCreateLessonMutation,
  useDeleteLessonMutation,
} = lessonsApi
