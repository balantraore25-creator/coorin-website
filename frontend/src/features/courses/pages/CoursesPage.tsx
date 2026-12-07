import { useMemo, useState } from "react"
import { Button, Flex, Heading, Input, Stack } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import { useCurrentUser } from "../../../hooks/useCurrentUser"
import { useDebounce } from "../../../hooks/useDebounce"
import CourseForm from "../components/CourseForm"
import CourseList from "../components/CourseList"
import { useCreateCourseMutation, useGetCoursesQuery } from "../coursesApi"

const CoursesPage = () => {
  const { isInstructor } = useCurrentUser()
  const { data: courses, isLoading, error } = useGetCoursesQuery()
  const [createCourse, { isLoading: creating, error: createError }] =
    useCreateCourseMutation()

  const [search, setSearch] = useState("")
  const debouncedSearch = useDebounce(search)
  const [showForm, setShowForm] = useState(false)

  const filtered = useMemo(() => {
    const term = debouncedSearch.trim().toLowerCase()
    return (courses ?? []).filter(
      (c) =>
        (c.active || isInstructor) &&
        (c.title.toLowerCase().includes(term) ||
          c.description.toLowerCase().includes(term) ||
          c.category.toLowerCase().includes(term))
    )
  }, [courses, debouncedSearch, isInstructor])

  if (isLoading) return <PageLoader />

  return (
    <Stack gap="6">
      <Flex justify="space-between" align="center" gap="4" wrap="wrap">
        <Heading as="h2" size="2xl">
          Catalogue des cours
        </Heading>
        {isInstructor && !showForm && (
          <Button onClick={() => setShowForm(true)}>Nouveau cours</Button>
        )}
      </Flex>

      {showForm && (
        <Stack gap="4" borderWidth="1px" borderRadius="md" p="6">
          <Heading as="h3" size="lg">
            Nouveau cours
          </Heading>
          <ErrorAlert error={createError} title="Création impossible" />
          <CourseForm
            submitLabel="Créer le cours"
            isLoading={creating}
            onCancel={() => setShowForm(false)}
            onSubmit={async (values) => {
              try {
                await createCourse(values).unwrap()
                setShowForm(false)
              } catch {
                // Affiché via ErrorAlert
              }
            }}
          />
        </Stack>
      )}

      <Input
        placeholder="Rechercher un cours"
        value={search}
        onChange={(e) => setSearch(e.target.value)}
        maxW="md"
      />

      <ErrorAlert error={error} />
      <CourseList courses={filtered} />
    </Stack>
  )
}

export default CoursesPage
