import type { ReactNode } from "react"
import { Link as RouterLink } from "react-router-dom"
import { Box, Button, Container, Flex, Heading, HStack } from "@chakra-ui/react"
import { useCurrentUser } from "../../hooks/useCurrentUser"
import { useLogoutMutation } from "../../features/auth/authApi"

const NavLink = ({ to, children }: { to: string; children: ReactNode }) => (
  <Button asChild variant="ghost" size="sm">
    <RouterLink to={to}>{children}</RouterLink>
  </Button>
)

const DashHeader = () => {
  const { isAuthenticated, isAdmin } = useCurrentUser()
  const [logout, { isLoading }] = useLogoutMutation()

  return (
    <Box
      as="header"
      position="sticky"
      top="0"
      zIndex="sticky"
      bg="bg"
      borderBottomWidth="1px"
      borderColor="border"
    >
      <Container maxW="7xl">
        <Flex align="center" justify="space-between" py="3" gap="4" wrap="wrap">
          <RouterLink to="/courses">
            <Heading as="h1" size="lg">
              E-Learning
            </Heading>
          </RouterLink>

          <HStack as="nav" gap="1" wrap="wrap">
            <NavLink to="/courses">Cours</NavLink>
            {isAuthenticated && (
              <>
                <NavLink to="/my-learning">Mon apprentissage</NavLink>
                <NavLink to="/certificates">Certificats</NavLink>
                <NavLink to="/payments">Paiements</NavLink>
              </>
            )}
            {isAdmin && <NavLink to="/admin/users">Utilisateurs</NavLink>}

            {isAuthenticated ? (
              <Button
                size="sm"
                variant="outline"
                loading={isLoading}
                onClick={() => logout()}
              >
                Se déconnecter
              </Button>
            ) : (
              <>
                <NavLink to="/login">Se connecter</NavLink>
                <Button asChild size="sm">
                  <RouterLink to="/register">Créer un compte</RouterLink>
                </Button>
              </>
            )}
          </HStack>
        </Flex>
      </Container>
    </Box>
  )
}

export default DashHeader
