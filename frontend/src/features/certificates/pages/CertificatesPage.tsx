import { Heading, SimpleGrid, Stack } from "@chakra-ui/react"
import EmptyState from "../../../components/common/EmptyState"
import ErrorAlert from "../../../components/common/ErrorAlert"
import PageLoader from "../../../components/common/PageLoader"
import CertificateCard from "../components/CertificateCard"
import { useGetMyCertificatesQuery } from "../certificatesApi"

const CertificatesPage = () => {
  const { data: certificates, isLoading, error } = useGetMyCertificatesQuery()

  if (isLoading) return <PageLoader />

  return (
    <Stack gap="6">
      <Heading as="h2" size="2xl">
        Mes certificats
      </Heading>
      <ErrorAlert error={error} />
      {certificates?.length === 0 && (
        <EmptyState message="Terminez un cours et réussissez son quiz pour obtenir un certificat." />
      )}
      <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} gap="6">
        {certificates?.map((c) => (
          <CertificateCard key={c.id} certificate={c} />
        ))}
      </SimpleGrid>
    </Stack>
  )
}

export default CertificatesPage
