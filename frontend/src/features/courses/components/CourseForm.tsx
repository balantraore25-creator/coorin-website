import { useState, type FormEvent } from "react"
import { Button, Field, HStack, Input, Stack, Textarea } from "@chakra-ui/react"
import type { CreateCourseDto } from "../types"

interface Props {
  initialValues?: CreateCourseDto
  submitLabel: string
  isLoading?: boolean
  onSubmit: (values: CreateCourseDto) => void | Promise<void>
  onCancel?: () => void
}

const EMPTY: CreateCourseDto = {
  title: "",
  description: "",
  category: "",
  price: 0,
}

const CourseForm = ({
  initialValues = EMPTY,
  submitLabel,
  isLoading,
  onSubmit,
  onCancel,
}: Props) => {
  const [values, setValues] = useState<CreateCourseDto>(initialValues)

  const set = <K extends keyof CreateCourseDto>(
    key: K,
    value: CreateCourseDto[K]
  ) => setValues((prev) => ({ ...prev, [key]: value }))

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    onSubmit(values)
  }

  return (
    <form onSubmit={handleSubmit}>
      <Stack gap="4">
        <Field.Root required>
          <Field.Label>Titre</Field.Label>
          <Input
            value={values.title}
            onChange={(e) => set("title", e.target.value)}
          />
        </Field.Root>

        <Field.Root required>
          <Field.Label>Description</Field.Label>
          <Textarea
            rows={4}
            value={values.description}
            onChange={(e) => set("description", e.target.value)}
          />
        </Field.Root>

        <HStack gap="4" align="start">
          <Field.Root required>
            <Field.Label>Catégorie</Field.Label>
            <Input
              value={values.category}
              onChange={(e) => set("category", e.target.value)}
            />
          </Field.Root>

          <Field.Root required>
            <Field.Label>Prix (0 = gratuit)</Field.Label>
            <Input
              type="number"
              min={0}
              step="0.01"
              value={values.price}
              onChange={(e) => set("price", Number(e.target.value))}
            />
          </Field.Root>
        </HStack>

        <HStack gap="3">
          <Button type="submit" loading={isLoading}>
            {submitLabel}
          </Button>
          {onCancel && (
            <Button type="button" variant="outline" onClick={onCancel}>
              Annuler
            </Button>
          )}
        </HStack>
      </Stack>
    </form>
  )
}

export default CourseForm
