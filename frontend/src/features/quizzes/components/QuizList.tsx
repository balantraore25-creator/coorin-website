import { Link as RouterLink } from "react-router-dom"
import { Link, Spinner, Stack, Text } from "@chakra-ui/react"
import { useGetQuizzesByLessonQuery } from "../quizzesApi"

interface Props {
  courseId: string
  lessonId: string
}

const QuizList = ({ courseId, lessonId }: Props) => {
  const { data: quizzes, isLoading } = useGetQuizzesByLessonQuery(lessonId)

  if (isLoading) return <Spinner size="sm" />

  const active = quizzes?.filter((q) => q.active) ?? []
  if (active.length === 0) {
    return <Text color="fg.muted">Aucun quiz pour cette leçon.</Text>
  }

  return (
    <Stack gap="1" as="ul" listStyleType="none">
      {active.map((quiz) => (
        <li key={quiz.id}>
          <Link asChild>
            <RouterLink to={`/courses/${courseId}/quizzes/${quiz.id}`}>
              {quiz.title}
            </RouterLink>
          </Link>
          <Text as="span" color="fg.muted" fontSize="sm">
            {" "}
            (réussite à {quiz.passingScore} %)
          </Text>
        </li>
      ))}
    </Stack>
  )
}

export default QuizList
