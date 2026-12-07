import { Link as RouterLink } from "react-router-dom"
import { Button, Heading, Stack, Text } from "@chakra-ui/react"

const NotFoundPage = () => (
  <Stack gap="4" align="center" py="16">
    <Heading as="h2" size="3xl">
      404
    </Heading>
    <Text color="fg.muted">Cette page n'existe pas.</Text>
    <Button asChild>
      <RouterLink to="/courses">Voir les cours</RouterLink>
    </Button>
  </Stack>
)

export default NotFoundPage
