import { Link as RouterLink } from "react-router-dom"
import { Badge, Button, Flex, Heading, HStack, Progress, Stack, Text } from "@chakra-ui/react"
import EmptyState from "../../../components/common/EmptyState"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import CourseTitle from "../../../components/common/CourseTitle"
import { useGetMyEnrollmentsQuery } from "../enrollmentsApi"

const MyEnrollmentsPage = () => {
  const { data: enrollments, isLoading, error } = useGetMyEnrollmentsQuery()

  if (isLoading) return <PageLoader />

  return (
    <Stack gap="6">
      <Heading as="h2" size="2xl">
        Mon apprentissage
      </Heading>
      <ErrorAlert error={error} />

      {enrollments?.length === 0 && (
        <EmptyState message="Vous n'êtes inscrit à aucun cours pour le moment." />
      )}

      <Stack gap="4">
        {enrollments?.map((enrollment) => (
          <Stack key={enrollment.id} borderWidth="1px" borderRadius="md" p="4" gap="3">
            <Flex justify="space-between" align="center" gap="4" wrap="wrap">
              <CourseTitle courseId={enrollment.courseId} fontWeight="semibold" />
              <HStack gap="2">
                {enrollment.certificateIssued && (
                  <Badge colorPalette="purple">Certificat obtenu</Badge>
                )}
                <Badge colorPalette={enrollment.completed ? "green" : "blue"}>
                  {enrollment.completed ? "Terminé" : "En cours"}
                </Badge>
              </HStack>
            </Flex>

            <Progress.Root value={enrollment.progress} size="sm">
              <Progress.Track>
                <Progress.Range />
              </Progress.Track>
            </Progress.Root>

            <Flex justify="space-between" align="center" gap="4" wrap="wrap">
              <Text fontSize="sm" color="fg.muted">
                {Math.round(enrollment.progress)} % terminé
                {enrollment.finalScore != null && ` · Note finale : ${enrollment.finalScore}`}
              </Text>
              <Button asChild size="sm" variant="outline">
                <RouterLink to={`/courses/${enrollment.courseId}`}>
                  Ouvrir le cours
                </RouterLink>
              </Button>
            </Flex>
          </Stack>
        ))}
      </Stack>
    </Stack>
  )
}

export default MyEnrollmentsPage
