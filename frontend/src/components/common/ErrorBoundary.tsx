import { Component, type ErrorInfo, type ReactNode } from "react"
import { Alert, Button, Stack } from "@chakra-ui/react"

interface Props {
  children: ReactNode
}

interface State {
  hasError: boolean
}

/** Évite l'écran blanc : une erreur de rendu affiche un message et propose de recharger. */
class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false }

  static getDerivedStateFromError(): State {
    return { hasError: true }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    // Brancher ici un service de suivi d'erreurs (Sentry, etc.)
    console.error("Erreur de rendu", error, info.componentStack)
  }

  render() {
    if (!this.state.hasError) return this.props.children

    return (
      <Stack gap="4" maxW="lg" mx="auto" py="16">
        <Alert.Root status="error">
          <Alert.Indicator />
          <Alert.Content>
            <Alert.Title>Une erreur inattendue est survenue</Alert.Title>
            <Alert.Description>
              Rechargez la page. Si le problème continue, contactez le support.
            </Alert.Description>
          </Alert.Content>
        </Alert.Root>
        <Button alignSelf="start" onClick={() => window.location.reload()}>
          Recharger la page
        </Button>
      </Stack>
    )
  }
}

export default ErrorBoundary
