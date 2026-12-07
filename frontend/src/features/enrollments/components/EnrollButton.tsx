import { Link as RouterLink, useNavigate } from "react-router-dom"
import { Button } from "@chakra-ui/react"
import { useCurrentUser } from "../../../hooks/useCurrentUser"
import { useEnrollMutation, useGetMyEnrollmentsQuery } from "../enrollmentsApi"

const EnrollButton = ({ courseId }: { courseId: string }) => {
  const navigate = useNavigate()
  const { isAuthenticated } = useCurrentUser()
  const { data: enrollments } = useGetMyEnrollmentsQuery(undefined, {
    skip: !isAuthenticated,
  })
  const [enroll, { isLoading }] = useEnrollMutation()

  const isEnrolled = enrollments?.some((e) => e.courseId === courseId)

  if (isEnrolled) {
    return (
      <Button asChild variant="outline">
        <RouterLink to="/my-learning">Continuer le cours</RouterLink>
      </Button>
    )
  }

  const handleClick = async () => {
    if (!isAuthenticated) {
      navigate("/login", { state: { from: `/courses/${courseId}` } })
      return
    }
    try {
      await enroll({ courseId }).unwrap()
      navigate("/my-learning")
    } catch {
      // L'erreur est gérée par l'API (statut 4xx/5xx)
    }
  }

  return (
    <Button loading={isLoading} onClick={handleClick}>
      S'inscrire gratuitement
    </Button>
  )
}

export default EnrollButton
