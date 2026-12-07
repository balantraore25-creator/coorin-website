import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList, providesList, providesOne } from "../../app/api/tags"
import type { Course, CreateCourseDto, UpdateCourseDto } from "./types"

export const coursesApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    getCourses: builder.query<Course[], void>({
      query: () => "/courses/",
      providesTags: (result) => providesList(result, "Course"),
    }),

    getCourse: builder.query<Course, string>({
      query: (id) => `/courses/${id}`,
      providesTags: (_res, _err, id) => providesOne("Course", id),
    }),

    createCourse: builder.mutation<Course, CreateCourseDto>({
      query: (body) => ({ url: "/courses/", method: "POST", body }),
      invalidatesTags: invalidatesList("Course"),
    }),

    // Le backend utilise PUT (remplacement) : envoyer tous les champs du formulaire
    updateCourse: builder.mutation<Course, UpdateCourseDto>({
      query: ({ id, ...body }) => ({ url: `/courses/${id}`, method: "PUT", body }),
      invalidatesTags: (_res, _err, { id }) => providesOne("Course", id),
    }),

    setCourseActive: builder.mutation<void, { id: string; active: boolean }>({
      query: ({ id, active }) => ({
        url: `/courses/${id}/${active ? "activate" : "deactivate"}`,
        method: "PATCH",
      }),
      invalidatesTags: (_res, _err, { id }) => providesOne("Course", id),
    }),

    deleteCourse: builder.mutation<void, string>({
      query: (id) => ({ url: `/courses/${id}`, method: "DELETE" }),
      invalidatesTags: (_res, _err, id) => [
        ...providesOne("Course", id),
        ...invalidatesList("Course"),
      ],
    }),
  }),
})

export const {
  useGetCoursesQuery,
  useGetCourseQuery,
  useCreateCourseMutation,
  useUpdateCourseMutation,
  useSetCourseActiveMutation,
  useDeleteCourseMutation,
} = coursesApi
