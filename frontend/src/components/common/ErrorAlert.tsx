import { Alert } from "@chakra-ui/react"
import type { FetchBaseQueryError } from "@reduxjs/toolkit/query"
import type { SerializedError } from "@reduxjs/toolkit"
import { getErrorMessage } from "../../app/api/errors"

interface Props {
  error: FetchBaseQueryError | SerializedError | undefined
  title?: string
}

const ErrorAlert = ({ error, title = "Une erreur est survenue" }: Props) => {
  if (!error) return null
  return (
    <Alert.Root status="error">
      <Alert.Indicator />
      <Alert.Content>
        <Alert.Title>{title}</Alert.Title>
        <Alert.Description>{getErrorMessage(error)}</Alert.Description>
      </Alert.Content>
    </Alert.Root>
  )
}

export default ErrorAlert
