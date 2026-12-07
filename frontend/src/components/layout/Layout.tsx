import { Outlet } from "react-router-dom"
import { Container, Flex } from "@chakra-ui/react"
import DashHeader from "./DashHeader"
import Footer from "./Footer"
import { useGetMeQuery } from "../../features/auth/authApi"

const Layout = () => {
  // Restaure la session au chargement de l'app (cookie -> utilisateur)
  useGetMeQuery()

  return (
    <Flex direction="column" minH="100vh">
      <DashHeader />
      <Container as="main" maxW="7xl" flex="1" py="8">
        <Outlet />
      </Container>
      <Footer />
    </Flex>
  )
}

export default Layout
