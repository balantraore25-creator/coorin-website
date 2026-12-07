import { createSlice, type PayloadAction } from "@reduxjs/toolkit"
import { sessionExpired } from "../../app/api/actions"
import type { User } from "../../types"

interface AuthState {
  user: User | null
}

const initialState: AuthState = { user: null }

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    setUser: (state, action: PayloadAction<User>) => {
      state.user = action.payload
    },
    clearUser: (state) => {
      state.user = null
    },
  },
  extraReducers: (builder) => {
    builder.addCase(sessionExpired, () => initialState)
  },
  selectors: {
    selectCurrentUser: (state) => state.user,
  },
})

export const { setUser, clearUser } = authSlice.actions
export const { selectCurrentUser } = authSlice.selectors
export default authSlice.reducer
