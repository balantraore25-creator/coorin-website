import type { ReactNode } from "react"
import { Heading, Spinner, Stack, Text } from "@chakra-ui/react"
import EmptyState from "../../../components/common/EmptyState"
import { useGetModulesByCourseQuery } from "../modulesApi"

interface Props {
  courseId: string
  /** Permet d'afficher les leçons sans que modules/ dépende de lessons/ */
  renderLessons?: (moduleId: string) => ReactNode
}

const ModuleList = ({ courseId, renderLessons }: Props) => {
  const { data: modules, isLoading, isError } = useGetModulesByCourseQuery(courseId)

  if (isLoading) return <Spinner />
  if (isError) return <Text color="fg.error">Impossible de charger le programme.</Text>
  if (!modules?.length) return <EmptyState message="Le programme n'est pas encore disponible." />

  const sorted = [...modules].sort((a, b) => a.order - b.order)

  return (
    <Stack gap="4">
      {sorted.map((module, index) => (
        <Stack key={module.id} borderWidth="1px" borderRadius="md" p="4" gap="2">
          <Heading as="h4" size="md">
            Module {index + 1} : {module.title}
          </Heading>
          {module.description && (
            <Text color="fg.muted" fontSize="sm">
              {module.description}
            </Text>
          )}
          {renderLessons?.(module.id)}
        </Stack>
      ))}
    </Stack>
  )
}

export default ModuleList
