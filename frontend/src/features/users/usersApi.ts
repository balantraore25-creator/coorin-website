import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList, providesList, providesOne } from "../../app/api/tags"
import type { User } from "../../types"
import type {
  SetUserActiveDto,
  UpdateUserProfileDto,
  UpdateUserRoleDto,
} from "./types"

export const usersApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    getUsers: builder.query<User[], void>({
      query: () => "/users/",
      providesTags: (result) => providesList(result, "User"),
    }),

    getUser: builder.query<User, string>({
      query: (id) => `/users/${id}`,
      providesTags: (_res, _err, id) => providesOne("User", id),
    }),

    updateUser: builder.mutation<User, UpdateUserProfileDto>({
      query: ({ id, ...body }) => ({ url: `/users/${id}`, method: "PUT", body }),
      invalidatesTags: (_res, _err, { id }) => providesOne("User", id),
    }),

    updateUserRole: builder.mutation<void, UpdateUserRoleDto>({
      query: ({ id, role }) => ({
        url: `/users/${id}/role/${role}`,
        method: "PATCH",
      }),
      invalidatesTags: (_res, _err, { id }) => providesOne("User", id),
    }),

    setUserActive: builder.mutation<void, SetUserActiveDto>({
      query: ({ id, active }) => ({
        url: `/users/${id}/${active ? "activate" : "deactivate"}`,
        method: "PATCH",
      }),
      invalidatesTags: (_res, _err, { id }) => providesOne("User", id),
    }),

    deleteUser: builder.mutation<void, string>({
      query: (id) => ({ url: `/users/${id}`, method: "DELETE" }),
      invalidatesTags: (_res, _err, id) => [
        ...providesOne("User", id),
        ...invalidatesList("User"),
      ],
    }),
  }),
})

export const {
  useGetUsersQuery,
  useGetUserQuery,
  useUpdateUserMutation,
  useUpdateUserRoleMutation,
  useSetUserActiveMutation,
  useDeleteUserMutation,
} = usersApi
