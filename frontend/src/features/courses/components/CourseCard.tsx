import { Link as RouterLink } from "react-router-dom"
import { Badge, Button, Card, HStack, Text } from "@chakra-ui/react"
import { formatPrice } from "../../../utils/format"
import type { Course } from "../types"

const CourseCard = ({ course }: { course: Course }) => (
  <Card.Root h="full">
    <Card.Body gap="3">
      <HStack gap="2">
        <Badge>{course.category}</Badge>
        {!course.active && <Badge colorPalette="orange">Inactif</Badge>}
      </HStack>
      <Card.Title>{course.title}</Card.Title>
      <Card.Description lineClamp="3">{course.description}</Card.Description>
    </Card.Body>
    <Card.Footer justifyContent="space-between">
      <Text fontWeight="semibold">{formatPrice(course.price)}</Text>
      <Button asChild size="sm">
        <RouterLink to={`/courses/${course.id}`}>Voir le cours</RouterLink>
      </Button>
    </Card.Footer>
  </Card.Root>
)

export default CourseCard
