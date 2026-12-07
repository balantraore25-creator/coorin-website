import { Text, type TextProps } from "@chakra-ui/react"
import { useGetCourseQuery, useGetCoursesQuery } from "../../features/courses/coursesApi"

interface Props extends TextProps {
  courseId?: string
}

/**
 * Affiche le titre d'un cours à partir du cache de la liste des cours.
 * La requête unitaire ne part que si le cours est absent de la liste.
 */
const CourseTitle = ({ courseId, ...textProps }: Props) => {
  const { fromList, listLoading } = useGetCoursesQuery(undefined, {
    skip: !courseId,
    selectFromResult: ({ data, isLoading }) => ({
      fromList: data?.find((c) => c.id === courseId),
      listLoading: isLoading,
    }),
  })
  const { data: single } = useGetCourseQuery(courseId ?? "", {
    skip: !courseId || listLoading || !!fromList,
  })

  const title = fromList?.title ?? single?.title
  return <Text {...textProps}>{title ?? (listLoading ? "Chargement…" : "Cours indisponible")}</Text>
}

export default CourseTitle
