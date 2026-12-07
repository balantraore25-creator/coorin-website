import { Link as RouterLink } from "react-router-dom"
import { Link, Spinner, Stack, Text } from "@chakra-ui/react"
import { useGetLessonsByModuleQuery } from "../lessonsApi"

interface Props {
  courseId: string
  moduleId: string
}

const LessonList = ({ courseId, moduleId }: Props) => {
  const { data: lessons, isLoading, isError } = useGetLessonsByModuleQuery(moduleId)

  if (isLoading) return <Spinner size="sm" />
  if (isError) return <Text color="fg.error">Impossible de charger les leçons.</Text>
  if (!lessons?.length) return <Text color="fg.muted">Aucune leçon dans ce module.</Text>

  // Pas de champ d'ordre sur les leçons : tri par date de création
  const sorted = [...lessons].sort((a, b) => a.createdAt.localeCompare(b.createdAt))

  return (
    <Stack gap="1" as="ul" listStyleType="none">
      {sorted.map((lesson) => (
        <li key={lesson.id}>
          <Link asChild>
            <RouterLink to={`/courses/${courseId}/lessons/${lesson.id}`}>
              {lesson.title}
            </RouterLink>
          </Link>
          {lesson.duration > 0 && (
            <Text as="span" color="fg.muted" fontSize="sm">
              {" "}
              ({lesson.duration} min)
            </Text>
          )}
        </li>
      ))}
    </Stack>
  )
}

export default LessonList
