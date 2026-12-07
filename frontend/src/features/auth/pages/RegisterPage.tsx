import { Heading, Stack } from "@chakra-ui/react"
import RegisterForm from "../components/RegisterForm"

const RegisterPage = () => (
  <Stack gap="6" maxW="md" mx="auto">
    <Heading as="h2" size="2xl">
      Créer un compte
    </Heading>
    <RegisterForm />
  </Stack>
)

export default RegisterPage
