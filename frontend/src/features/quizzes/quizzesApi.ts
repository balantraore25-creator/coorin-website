import { apiSlice } from "../../app/api/apiSlice"
import { providesList, providesOne } from "../../app/api/tags"
import type { Question, Quiz } from "./types"

export const quizzesApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    getQuizzesByLesson: builder.query<Quiz[], string>({
      query: (lessonId) => `/quizzes/lesson/${lessonId}`,
      providesTags: (result) => providesList(result, "Quiz"),
    }),

    getQuiz: builder.query<Quiz, string>({
      query: (id) => `/quizzes/${id}`,
      providesTags: (_res, _err, id) => providesOne("Quiz", id),
    }),

    getQuestions: builder.query<Question[], string>({
      query: (quizId) => `/questions/quiz/${quizId}`,
      providesTags: (result) => providesList(result, "Question"),
    }),
  }),
})

export const {
  useGetQuizzesByLessonQuery,
  useGetQuizQuery,
  useGetQuestionsQuery,
} = quizzesApi
