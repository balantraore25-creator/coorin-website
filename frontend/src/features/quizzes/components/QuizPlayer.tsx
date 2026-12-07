import { useState } from "react"
import { Button, RadioGroup, Stack, Text } from "@chakra-ui/react"
import type { AnswerDto, Question } from "../types"

interface Props {
  questions: Question[]
  isSubmitting?: boolean
  onSubmit: (answers: AnswerDto[]) => void
}

// Le backend n'accepte qu'une réponse par question (correct_answer: str)
const QuizPlayer = ({ questions, isSubmitting, onSubmit }: Props) => {
  // questionId -> texte de l'option choisie
  const [selected, setSelected] = useState<Record<string, string>>({})

  const sorted = questions.filter((q) => q.active).sort((a, b) => a.order - b.order)
  const allAnswered = sorted.every((q) => selected[q.id] !== undefined)

  const handleSubmit = () =>
    onSubmit(
      sorted.map((q) => ({ questionId: q.id, selectedAnswer: selected[q.id] }))
    )

  return (
    <Stack gap="8">
      {sorted.map((q, qi) => (
        <Stack key={q.id} gap="3">
          <Text fontWeight="semibold">
            {qi + 1}. {q.question}{" "}
            <Text as="span" fontWeight="normal" color="fg.muted" fontSize="sm">
              ({q.points} pt{q.points > 1 ? "s" : ""})
            </Text>
          </Text>

          <RadioGroup.Root
            value={selected[q.id] ?? ""}
            onValueChange={(e) => {
              const value = e.value
              if (value) setSelected((prev) => ({ ...prev, [q.id]: value }))
            }}
          >
            <Stack gap="2">
              {q.options.map((option) => (
                <RadioGroup.Item key={option} value={option}>
                  <RadioGroup.ItemHiddenInput />
                  <RadioGroup.ItemIndicator />
                  <RadioGroup.ItemText>{option}</RadioGroup.ItemText>
                </RadioGroup.Item>
              ))}
            </Stack>
          </RadioGroup.Root>
        </Stack>
      ))}

      <Button
        alignSelf="start"
        disabled={!allAnswered}
        loading={isSubmitting}
        onClick={handleSubmit}
      >
        Envoyer mes réponses
      </Button>
    </Stack>
  )
}

export default QuizPlayer
