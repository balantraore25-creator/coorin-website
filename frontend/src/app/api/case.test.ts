import { describe, expect, it } from "vitest"
import { camelizeKeys, snakeizeKeys } from "./case"

describe("camelizeKeys", () => {
  it("convertit snake_case en camelCase et _id en id, récursivement", () => {
    const input = { _id: "1", course_id: "a", nested: [{ user_id: "u" }] }
    expect(camelizeKeys(input)).toEqual({ id: "1", courseId: "a", nested: [{ userId: "u" }] })
  })

  it("laisse les valeurs non objet intactes", () => {
    expect(camelizeKeys("texte")).toBe("texte")
    expect(camelizeKeys(null)).toBeNull()
    expect(camelizeKeys(3)).toBe(3)
  })
})

describe("snakeizeKeys", () => {
  it("convertit camelCase en snake_case, récursivement", () => {
    const input = { courseId: "a", answers: [{ questionId: "q", selectedAnswer: "x" }] }
    expect(snakeizeKeys(input)).toEqual({
      course_id: "a",
      answers: [{ question_id: "q", selected_answer: "x" }],
    })
  })
})
