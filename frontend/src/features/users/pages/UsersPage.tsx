import { Heading, Stack } from "@chakra-ui/react"
import EmptyState from "../../../components/common/EmptyState"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import UserRow from "../components/UserRow"
import { useGetUsersQuery } from "../usersApi"

const UsersPage = () => {
  const { data: users, isLoading, error } = useGetUsersQuery()

  if (isLoading) return <PageLoader />

  return (
    <Stack gap="6">
      <Heading as="h2" size="2xl">
        Utilisateurs
      </Heading>
      <ErrorAlert error={error} />
      {users?.length === 0 && <EmptyState message="Aucun utilisateur." />}
      <Stack gap="3">
        {users?.map((user) => (
          <UserRow key={user.id} user={user} />
        ))}
      </Stack>
    </Stack>
  )
}

export default UsersPage
