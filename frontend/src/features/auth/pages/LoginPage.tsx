import { Heading, Stack } from "@chakra-ui/react"
import LoginForm from "../components/LoginForm"

const LoginPage = () => (
  <Stack gap="6" maxW="md" mx="auto">
    <Heading as="h2" size="2xl">
      Connexion
    </Heading>
    <LoginForm />
  </Stack>
)

export default LoginPage
