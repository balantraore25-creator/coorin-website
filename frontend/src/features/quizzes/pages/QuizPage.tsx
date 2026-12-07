import { Link as RouterLink, useParams } from "react-router-dom"
import { Alert, Button, Heading, Stack, Text } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import { useGetMyEnrollmentsQuery } from "../../enrollments/enrollmentsApi"
import { useSubmitAttemptMutation } from "../attemptsApi"
import QuizPlayer from "../components/QuizPlayer"
import { useGetQuestionsQuery, useGetQuizQuery } from "../quizzesApi"

const QuizPage = () => {
  const { courseId = "", quizId = "" } = useParams()
  const quiz = useGetQuizQuery(quizId)
  const questions = useGetQuestionsQuery(quizId)
  const enrollments = useGetMyEnrollmentsQuery()
  const [submitAttempt, submission] = useSubmitAttemptMutation()

  if (quiz.isLoading || questions.isLoading || enrollments.isLoading) {
    return <PageLoader />
  }
  if (!quiz.data) return <ErrorAlert error={quiz.error} title="Quiz introuvable" />

  // Le backend rattache chaque tentative à une inscription
  const enrollment = enrollments.data?.find((e) => e.courseId === courseId)
  const result = submission.data

  return (
    <Stack gap="6" maxW="3xl" mx="auto">
      <Button asChild variant="ghost" alignSelf="start" size="sm">
        <RouterLink to={`/courses/${courseId}`}>Retour au cours</RouterLink>
      </Button>

      <Heading as="h2" size="2xl">
        {quiz.data.title}
      </Heading>
      {quiz.data.description && <Text color="fg.muted">{quiz.data.description}</Text>}
      <Text fontSize="sm">
        Score minimum pour réussir : {quiz.data.passingScore} % · {quiz.data.maxAttempts}{" "}
        tentative{quiz.data.maxAttempts > 1 ? "s" : ""} maximum
        {quiz.data.timeLimit ? ` · Durée : ${quiz.data.timeLimit} min` : ""}
      </Text>

      {!enrollment && (
        <Alert.Root status="warning">
          <Alert.Indicator />
          <Alert.Content>
            <Alert.Title>Inscription requise</Alert.Title>
            <Alert.Description>
              Inscrivez-vous à ce cours pour passer le quiz.
            </Alert.Description>
          </Alert.Content>
        </Alert.Root>
      )}

      <ErrorAlert error={questions.error} />
      <ErrorAlert error={submission.error} title="Envoi impossible" />

      {result && (
        <Alert.Root status={result.passed ? "success" : "warning"}>
          <Alert.Indicator />
          <Alert.Content>
            <Alert.Title>{result.passed ? "Quiz réussi" : "Quiz non validé"}</Alert.Title>
            <Alert.Description>
              Score : {result.score} / {result.maxScore} points ({result.percentage} %).
              {!result.passed && " Vous pouvez réessayer si des tentatives restent."}
            </Alert.Description>
          </Alert.Content>
        </Alert.Root>
      )}

      {questions.data && enrollment && (
        <QuizPlayer
          // Réinitialise les réponses après chaque envoi
          key={result ? `done-${submission.requestId}` : "initial"}
          questions={questions.data}
          isSubmitting={submission.isLoading}
          onSubmit={(answers) =>
            submitAttempt({ quizId, enrollmentId: enrollment.id, answers })
          }
        />
      )}
    </Stack>
  )
}

export default QuizPage
