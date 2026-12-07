import { Box, Container, Text } from "@chakra-ui/react"

const Footer = () => (
  <Box as="footer" borderTopWidth="1px" borderColor="border" py="6">
    <Container maxW="7xl">
      <Text fontSize="sm" color="fg.muted">
        © {new Date().getFullYear()} E-Learning. Tous droits réservés.
      </Text>
    </Container>
  </Box>
)

export default Footer
