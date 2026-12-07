/** Mêmes règles que validate_password_strength côté backend. */
const RULES: { test: (p: string) => boolean; message: string }[] = [
  { test: (p) => p.length >= 8, message: "8 caractères minimum" },
  { test: (p) => /[A-Z]/.test(p), message: "une majuscule" },
  { test: (p) => /[a-z]/.test(p), message: "une minuscule" },
  { test: (p) => /\d/.test(p), message: "un chiffre" },
  {
    test: (p) => /[!@#$%^&*()_+\-=[\]{};':"\\|,.<>\/?]/.test(p),
    message: "un caractère spécial",
  },
]

export const getPasswordError = (password: string): string | null => {
  const missing = RULES.filter((r) => !r.test(password)).map((r) => r.message)
  return missing.length > 0
    ? `Le mot de passe doit contenir : ${missing.join(", ")}.`
    : null
}
