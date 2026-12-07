import { Badge, Button, Flex, HStack, NativeSelect, Text } from "@chakra-ui/react"
import type { Role, User } from "../../../types"
import {
  useDeleteUserMutation,
  useSetUserActiveMutation,
  useUpdateUserRoleMutation,
} from "../usersApi"

const ROLE_LABELS: Record<Role, string> = {
  student: "Étudiant",
  instructor: "Formateur",
  admin: "Administrateur",
}

const UserRow = ({ user }: { user: User }) => {
  const [updateRole, { isLoading: updating }] = useUpdateUserRoleMutation()
  const [setActive, { isLoading: toggling }] = useSetUserActiveMutation()
  const [deleteUser, { isLoading: deleting }] = useDeleteUserMutation()

  return (
    <Flex
      align="center"
      justify="space-between"
      gap="4"
      wrap="wrap"
      borderWidth="1px"
      borderRadius="md"
      p="4"
    >
      <div>
        <Text fontWeight="medium">{user.username}</Text>
        <Text fontSize="sm" color="fg.muted">
          {user.email}
        </Text>
      </div>

      <HStack gap="3" wrap="wrap">
        <Badge colorPalette={user.active ? "green" : "gray"}>
          {user.active ? "Actif" : "Inactif"}
        </Badge>

        <NativeSelect.Root size="sm" width="40" disabled={updating}>
          <NativeSelect.Field
            value={user.role}
            onChange={(e) =>
              updateRole({ id: user.id, role: e.currentTarget.value as Role })
            }
          >
            {(Object.keys(ROLE_LABELS) as Role[]).map((role) => (
              <option key={role} value={role}>
                {ROLE_LABELS[role]}
              </option>
            ))}
          </NativeSelect.Field>
          <NativeSelect.Indicator />
        </NativeSelect.Root>

        <Button
          size="sm"
          variant="outline"
          loading={toggling}
          onClick={() => setActive({ id: user.id, active: !user.active })}
        >
          {user.active ? "Désactiver" : "Activer"}
        </Button>

        <Button
          size="sm"
          variant="outline"
          colorPalette="red"
          loading={deleting}
          onClick={() => {
            if (window.confirm(`Supprimer ${user.username} ?`)) deleteUser(user.id)
          }}
        >
          Supprimer
        </Button>
      </HStack>
    </Flex>
  )
}

export default UserRow
