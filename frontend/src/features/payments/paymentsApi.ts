import { apiSlice } from "../../app/api/apiSlice"
import { invalidatesList, providesList } from "../../app/api/tags"
import type { CreatePaymentDto, Payment } from "./types"

export const paymentsApi = apiSlice.injectEndpoints({
  endpoints: (builder) => ({
    // Route à créer côté backend : l'utilisateur vient du token
    getMyPayments: builder.query<Payment[], void>({
      query: () => "/payments/me",
      providesTags: (result) => providesList(result, "Payment"),
    }),

    createPayment: builder.mutation<Payment, CreatePaymentDto>({
      query: (body) => ({ url: "/payments/", method: "POST", body }),
      invalidatesTags: invalidatesList("Payment"),
    }),
  }),
})

export const { useGetMyPaymentsQuery, useCreatePaymentMutation } = paymentsApi
