import { createAction } from "@reduxjs/toolkit"

/** Émise quand le refresh du token échoue : la session est perdue. */
export const sessionExpired = createAction("auth/sessionExpired")
