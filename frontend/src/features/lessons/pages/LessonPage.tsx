import { Link as RouterLink, useParams } from "react-router-dom"
import { Box, Button, Heading, Stack, Text } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import QuizList from "../../quizzes/components/QuizList"
import { useCompleteLessonMutation, useGetLessonQuery } from "../lessonsApi"

const LessonPage = () => {
  const { courseId = "", lessonId = "" } = useParams()
  const { data: lesson, isLoading, error } = useGetLessonQuery(lessonId)
  const [completeLesson, { data: completion, isLoading: completing, error: completeError }] =
    useCompleteLessonMutation()

  if (isLoading) return <PageLoader />
  if (error || !lesson) return <ErrorAlert error={error} title="Leçon introuvable" />

  return (
    <Stack gap="6" maxW="3xl" mx="auto">
      <Button asChild variant="ghost" alignSelf="start" size="sm">
        <RouterLink to={`/courses/${courseId}`}>Retour au cours</RouterLink>
      </Button>

      <Heading as="h2" size="2xl">
        {lesson.title}
      </Heading>

      {lesson.videoUrl && (
        <Box borderRadius="md" overflow="hidden" bg="black">
          <video src={lesson.videoUrl} controls style={{ width: "100%" }} />
        </Box>
      )}

      <Text whiteSpace="pre-wrap" lineHeight="tall">
        {lesson.content}
      </Text>

      <Stack gap="3" alignItems="start">
        <Button
          loading={completing}
          disabled={!!completion}
          onClick={() => completeLesson(lesson.id)}
        >
          {completion ? "Leçon terminée" : "Marquer comme terminée"}
        </Button>
        {completion && (
          <Text fontSize="sm" color="fg.muted">
            Progression du cours : {completion.progress} %
          </Text>
        )}
        <ErrorAlert error={completeError} title="Action impossible" />
      </Stack>

      {/* Les quiz sont rattachés aux leçons dans le backend */}
      <Stack gap="3">
        <Heading as="h3" size="lg">
          Quiz de cette leçon
        </Heading>
        <QuizList courseId={courseId} lessonId={lesson.id} />
      </Stack>
    </Stack>
  )
}

export default LessonPage
