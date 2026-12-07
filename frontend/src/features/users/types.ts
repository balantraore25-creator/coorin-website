import type { Role } from "../../types"

/** Profil modifiable : le rôle et l'état passent par des routes dédiées. */
export interface UpdateUserProfileDto {
  id: string
  username?: string
  email?: string
}

export interface UpdateUserRoleDto {
  id: string
  role: Role
}

export interface SetUserActiveDto {
  id: string
  active: boolean
}
