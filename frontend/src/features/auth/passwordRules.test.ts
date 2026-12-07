import { describe, expect, it } from "vitest"
import { getPasswordError } from "./passwordRules"

describe("getPasswordError", () => {
  it("accepte un mot de passe conforme", () => {
    expect(getPasswordError("Str0ng!Pass")).toBeNull()
  })

  it("liste ce qui manque", () => {
    const message = getPasswordError("abc")
    expect(message).toContain("8 caractères minimum")
    expect(message).toContain("une majuscule")
    expect(message).toContain("un chiffre")
    expect(message).toContain("un caractère spécial")
  })

  it("exige un caractère spécial", () => {
    expect(getPasswordError("Abcdefg1")).toContain("un caractère spécial")
  })
})
