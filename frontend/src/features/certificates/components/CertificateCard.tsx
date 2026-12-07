import { Card, Text } from "@chakra-ui/react"
import CourseTitle from "../../../components/common/CourseTitle"
import { formatDate } from "../../../utils/format"
import type { Certificate } from "../types"

const CertificateCard = ({ certificate }: { certificate: Certificate }) => (
  <Card.Root>
    <Card.Body gap="2">
      <CourseTitle courseId={certificate.courseId} fontWeight="semibold" fontSize="lg" />
      <Text fontSize="sm" color="fg.muted">
        Délivré le {formatDate(certificate.issuedAt)}
      </Text>
      <Text fontSize="sm">Numéro : {certificate.certificateNumber}</Text>
    </Card.Body>
  </Card.Root>
)

export default CertificateCard
