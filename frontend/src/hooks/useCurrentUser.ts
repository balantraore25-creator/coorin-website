import { useAppSelector } from "../app/hooks"
import { selectCurrentUser } from "../features/auth/authSlice"

/** Utilisateur connecté (null si anonyme) + helpers de rôle. */
export function useCurrentUser() {
  const user = useAppSelector(selectCurrentUser)
  return {
    user,
    isAuthenticated: user !== null,
    isAdmin: user?.role === "admin",
    isInstructor: user?.role === "instructor" || user?.role === "admin",
  }
}
