import { SimpleGrid } from "@chakra-ui/react"
import EmptyState from "../../../components/common/EmptyState"
import type { Course } from "../types"
import CourseCard from "./CourseCard"

const CourseList = ({ courses }: { courses: Course[] }) => {
  if (courses.length === 0) {
    return <EmptyState message="Aucun cours ne correspond à votre recherche." />
  }

  return (
    <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} gap="6">
      {courses.map((course) => (
        <CourseCard key={course.id} course={course} />
      ))}
    </SimpleGrid>
  )
}

export default CourseList
