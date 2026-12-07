import { useState, type FormEvent } from "react"
import { Link as RouterLink, useNavigate } from "react-router-dom"
import { Button, Field, Input, Link, Stack, Text } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import { useLoginMutation, useRegisterMutation } from "../authApi"
import { getPasswordError } from "../passwordRules"

const RegisterForm = () => {
  const [username, setUsername] = useState("")
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [register, { isLoading: registering, error: registerError }] =
    useRegisterMutation()
  const [login, { isLoading: loggingIn, error: loginError }] = useLoginMutation()
  const navigate = useNavigate()

  const passwordError = password ? getPasswordError(password) : null

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    if (getPasswordError(password)) return
    try {
      await register({ username, email, password }).unwrap()
      // register() ne crée pas de session : on connecte la personne ensuite
      await login({ email, password }).unwrap()
      navigate("/my-learning", { replace: true })
    } catch {
      // Affiché via ErrorAlert
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <Stack gap="4">
        <ErrorAlert error={registerError ?? loginError} title="Inscription impossible" />

        <Field.Root required>
          <Field.Label>Nom d'utilisateur</Field.Label>
          <Input
            autoComplete="username"
            minLength={3}
            maxLength={50}
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
          <Field.HelperText>Entre 3 et 50 caractères.</Field.HelperText>
        </Field.Root>

        <Field.Root required>
          <Field.Label>Adresse e-mail</Field.Label>
          <Input
            type="email"
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
          />
        </Field.Root>

        <Field.Root required invalid={passwordError !== null}>
          <Field.Label>Mot de passe</Field.Label>
          <Input
            type="password"
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          {passwordError ? (
            <Field.ErrorText>{passwordError}</Field.ErrorText>
          ) : (
            <Field.HelperText>
              8 caractères minimum, avec majuscule, minuscule, chiffre et caractère spécial.
            </Field.HelperText>
          )}
        </Field.Root>

        <Button type="submit" loading={registering || loggingIn}>
          Créer mon compte
        </Button>

        <Text fontSize="sm" color="fg.muted">
          Déjà inscrit ?{" "}
          <Link asChild>
            <RouterLink to="/login">Se connecter</RouterLink>
          </Link>
        </Text>
      </Stack>
    </form>
  )
}

export default RegisterForm
