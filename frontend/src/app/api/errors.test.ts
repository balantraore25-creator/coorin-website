import { describe, expect, it } from "vitest"
import { getErrorMessage } from "./errors"

describe("getErrorMessage", () => {
  it("renvoie vide quand il n'y a pas d'erreur", () => {
    expect(getErrorMessage(undefined)).toBe("")
  })

  it("lit detail quand c'est une chaîne", () => {
    expect(getErrorMessage({ status: 401, data: { detail: "Invalid credentials" } })).toBe(
      "Invalid credentials"
    )
  })

  it("assemble les messages d'une erreur de validation 422", () => {
    const error = {
      status: 422,
      data: {
        detail: [
          { loc: ["body", "password"], msg: "trop court" },
          { loc: ["body", "email"], msg: "invalide" },
        ],
      },
    }
    expect(getErrorMessage(error)).toBe("trop court, invalide")
  })

  it("retombe sur le code HTTP", () => {
    expect(getErrorMessage({ status: 500, data: undefined })).toBe("Erreur 500")
  })
})
