import { useState } from "react"
import { useNavigate } from "react-router-dom"
import { Button, HStack, NativeSelect } from "@chakra-ui/react"
import ErrorAlert from "../../../components/common/ErrorAlert"
import { useCurrentUser } from "../../../hooks/useCurrentUser"
import { formatPrice } from "../../../utils/format"
import { useCreatePaymentMutation } from "../paymentsApi"
import { PAYMENT_METHODS } from "../types"

interface Props {
  courseId: string
  price: number
}

const CheckoutButton = ({ courseId, price }: Props) => {
  const navigate = useNavigate()
  const { isAuthenticated } = useCurrentUser()
  const [method, setMethod] = useState<string>(PAYMENT_METHODS[0].value)
  const [createPayment, { isLoading, error }] = useCreatePaymentMutation()

  const handleClick = async () => {
    if (!isAuthenticated) {
      navigate("/login", { state: { from: `/courses/${courseId}` } })
      return
    }
    try {
      await createPayment({ courseId, method }).unwrap()
      navigate("/payments")
    } catch {
      // Affiché via ErrorAlert
    }
  }

  return (
    <>
      <HStack gap="3">
        <NativeSelect.Root size="sm" width="48">
          <NativeSelect.Field
            value={method}
            onChange={(e) => setMethod(e.currentTarget.value)}
          >
            {PAYMENT_METHODS.map((m) => (
              <option key={m.value} value={m.value}>
                {m.label}
              </option>
            ))}
          </NativeSelect.Field>
          <NativeSelect.Indicator />
        </NativeSelect.Root>

        <Button loading={isLoading} onClick={handleClick}>
          Acheter pour {formatPrice(price)}
        </Button>
      </HStack>
      <ErrorAlert error={error} title="Paiement impossible" />
    </>
  )
}

export default CheckoutButton
