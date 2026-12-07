import { Box, Text } from "@chakra-ui/react"

const EmptyState = ({ message }: { message: string }) => (
  <Box borderWidth="1px" borderStyle="dashed" borderRadius="md" p="8">
    <Text color="fg.muted" textAlign="center">
      {message}
    </Text>
  </Box>
)

export default EmptyState
