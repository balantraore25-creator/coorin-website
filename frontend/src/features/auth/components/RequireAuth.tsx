import { Navigate, Outlet, useLocation } from "react-router-dom"
import PageLoader from "../../../components/common/PageLoader"
import { useCurrentUser } from "../../../hooks/useCurrentUser"
import type { Role } from "../../../types"
import { useGetMeQuery } from "../authApi"

interface Props {
  allowedRoles?: Role[]
}

const RequireAuth = ({ allowedRoles }: Props) => {
  const location = useLocation()
  const { user } = useCurrentUser()
  const { isLoading } = useGetMeQuery()

  if (isLoading && !user) return <PageLoader />

  if (!user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/courses" replace />
  }

  return <Outlet />
}

export default RequireAuth
