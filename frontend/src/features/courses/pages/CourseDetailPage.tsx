import { useState } from "react"
import { useNavigate, useParams } from "react-router-dom"
import { Badge, Button, Flex, Heading, HStack, Stack, Text } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import { useCurrentUser } from "../../../hooks/useCurrentUser"
import { formatPrice } from "../../../utils/format"
import EnrollButton from "../../enrollments/components/EnrollButton"
import LessonList from "../../lessons/components/LessonList"
import ModuleList from "../../modules/components/ModuleList"
import CheckoutButton from "../../payments/components/CheckoutButton"
import CourseForm from "../components/CourseForm"
import {
  useDeleteCourseMutation,
  useGetCourseQuery,
  useSetCourseActiveMutation,
  useUpdateCourseMutation,
} from "../coursesApi"

const CourseDetailPage = () => {
  const { courseId = "" } = useParams()
  const navigate = useNavigate()
  const { user, isAdmin, isInstructor, isAuthenticated } = useCurrentUser()

  const { data: course, isLoading, error } = useGetCourseQuery(courseId)
  const [updateCourse, { isLoading: updating, error: updateError }] =
    useUpdateCourseMutation()
  const [setActive, { isLoading: togglingActive }] = useSetCourseActiveMutation()
  const [deleteCourse, { isLoading: deleting }] = useDeleteCourseMutation()
  const [editing, setEditing] = useState(false)

  if (isLoading) return <PageLoader />
  if (error || !course) return <ErrorAlert error={error} title="Cours introuvable" />

  // Le backend réserve ces actions aux formateurs et administrateurs
  const canManage = isAdmin || (isInstructor && user?.id === course.instructorId)

  const handleDelete = async () => {
    if (!window.confirm("Supprimer définitivement ce cours ?")) return
    try {
      await deleteCourse(course.id).unwrap()
      navigate("/courses")
    } catch {
      // L'erreur est gérée par l'API (statut 4xx/5xx)
    }
  }

  return (
    <Stack gap="8">
      <Stack gap="3">
        <HStack gap="2">
          <Badge>{course.category}</Badge>
          {!course.active && <Badge colorPalette="orange">Inactif</Badge>}
        </HStack>

        <Heading as="h2" size="3xl">
          {course.title}
        </Heading>
        <Text maxW="3xl" color="fg.muted" whiteSpace="pre-wrap">
          {course.description}
        </Text>

        <Flex align="center" gap="4" wrap="wrap">
          <Text fontSize="xl" fontWeight="semibold">
            {formatPrice(course.price)}
          </Text>
          {course.price > 0 ? (
            <CheckoutButton courseId={course.id} price={course.price} />
          ) : (
            <EnrollButton courseId={course.id} />
          )}
        </Flex>

        {canManage && (
          <HStack gap="3" wrap="wrap">
            <Button variant="outline" size="sm" onClick={() => setEditing((v) => !v)}>
              {editing ? "Fermer l'édition" : "Modifier"}
            </Button>
            <Button
              variant="outline"
              size="sm"
              loading={togglingActive}
              onClick={() => setActive({ id: course.id, active: !course.active })}
            >
              {course.active ? "Désactiver" : "Activer"}
            </Button>
            <Button
              variant="outline"
              colorPalette="red"
              size="sm"
              loading={deleting}
              onClick={handleDelete}
            >
              Supprimer
            </Button>
          </HStack>
        )}
      </Stack>

      {editing && canManage && (
        <Stack gap="4" borderWidth="1px" borderRadius="md" p="6">
          <ErrorAlert error={updateError} title="Modification impossible" />
          <CourseForm
            submitLabel="Enregistrer"
            isLoading={updating}
            initialValues={{
              title: course.title,
              description: course.description,
              category: course.category,
              price: course.price,
            }}
            onCancel={() => setEditing(false)}
            onSubmit={async (values) => {
              try {
                await updateCourse({ id: course.id, ...values }).unwrap()
                setEditing(false)
              } catch {
                // Affiché via ErrorAlert
              }
            }}
          />
        </Stack>
      )}

      <Stack gap="4">
        <Heading as="h3" size="xl">
          Programme
        </Heading>
        <ModuleList
          courseId={course.id}
          // Le contenu des leçons n'est accessible qu'aux utilisateurs connectés
          renderLessons={
            isAuthenticated
              ? (moduleId) => <LessonList courseId={course.id} moduleId={moduleId} />
              : undefined
          }
        />
      </Stack>
    </Stack>
  )
}

export default CourseDetailPage
