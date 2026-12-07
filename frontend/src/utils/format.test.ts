import { describe, expect, it } from "vitest"
import { formatDate, formatPrice } from "./format"

describe("formatPrice", () => {
  it("affiche Gratuit pour 0", () => {
    expect(formatPrice(0)).toBe("Gratuit")
  })

  it("formate un montant avec sa devise", () => {
    expect(formatPrice(10, "EUR")).toContain("10")
  })
})

describe("formatDate", () => {
  it("renvoie une chaîne vide si la date est absente", () => {
    expect(formatDate("")).toBe("")
  })

  it("formate une date ISO en français", () => {
    expect(formatDate("2026-12-05T10:00:00Z")).toContain("2026")
  })
})
