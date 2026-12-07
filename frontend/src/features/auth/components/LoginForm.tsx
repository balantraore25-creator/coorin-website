import { useState, type FormEvent } from "react"
import { Link as RouterLink, useLocation, useNavigate } from "react-router-dom"
import { Button, Field, Input, Link, Stack, Text } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import { useLoginMutation } from "../authApi"

const LoginForm = () => {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [login, { isLoading, error }] = useLoginMutation()
  const navigate = useNavigate()
  const location = useLocation()
  const from = (location.state as { from?: string } | null)?.from ?? "/my-learning"

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    try {
      await login({ email, password }).unwrap()
      navigate(from, { replace: true })
    } catch {
      // Affiché via ErrorAlert
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <Stack gap="4">
        <ErrorAlert error={error} title="Connexion impossible" />

        <Field.Root required>
          <Field.Label>Adresse e-mail</Field.Label>
          <Input
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </Field.Root>

        <Field.Root required>
          <Field.Label>Mot de passe</Field.Label>
          <Input
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </Field.Root>

        <Button type="submit" loading={isLoading}>
          Se connecter
        </Button>

        <Text fontSize="sm" color="fg.muted">
          Pas encore de compte ?{" "}
          <Link asChild>
            <RouterLink to="/register">Créer un compte</RouterLink>
          </Link>
        </Text>
      </Stack>
    </form>
  )
}

export default LoginForm
