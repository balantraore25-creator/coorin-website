import { lazy, Suspense } from "react"
import { Navigate, Route, Routes } from "react-router-dom"
import ErrorBoundary from "./components/common/ErrorBoundary"
import NotFoundPage from "./components/common/NotFoundPage"
import PageLoader from "./components/common/PageLoader"
import Layout from "./components/layout/Layout"
import RequireAuth from "./features/auth/components/RequireAuth"

// Chaque page est chargée à la demande : le bundle initial reste léger
const LoginPage = lazy(() => import("./features/auth/pages/LoginPage"))
const RegisterPage = lazy(() => import("./features/auth/pages/RegisterPage"))
const CoursesPage = lazy(() => import("./features/courses/pages/CoursesPage"))
const CourseDetailPage = lazy(() => import("./features/courses/pages/CourseDetailPage"))
const MyEnrollmentsPage = lazy(() => import("./features/enrollments/pages/MyEnrollmentsPage"))
const LessonPage = lazy(() => import("./features/lessons/pages/LessonPage"))
const QuizPage = lazy(() => import("./features/quizzes/pages/QuizPage"))
const CertificatesPage = lazy(() => import("./features/certificates/pages/CertificatesPage"))
const PaymentsPage = lazy(() => import("./features/payments/pages/PaymentsPage"))
const UsersPage = lazy(() => import("./features/users/pages/UsersPage"))

const App = () => (
  <ErrorBoundary>
    <Suspense fallback={<PageLoader />}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Navigate to="/courses" replace />} />

          {/* Public */}
          <Route path="login" element={<LoginPage />} />
          <Route path="register" element={<RegisterPage />} />
          <Route path="courses" element={<CoursesPage />} />
          <Route path="courses/:courseId" element={<CourseDetailPage />} />

          {/* Connecté */}
          <Route element={<RequireAuth />}>
            <Route path="my-learning" element={<MyEnrollmentsPage />} />
            <Route path="courses/:courseId/lessons/:lessonId" element={<LessonPage />} />
            <Route path="courses/:courseId/quizzes/:quizId" element={<QuizPage />} />
            <Route path="certificates" element={<CertificatesPage />} />
            <Route path="payments" element={<PaymentsPage />} />
          </Route>

          {/* Administrateur */}
          <Route element={<RequireAuth allowedRoles={["admin"]} />}>
            <Route path="admin/users" element={<UsersPage />} />
          </Route>

          <Route path="*" element={<NotFoundPage />} />
        </Route>
      </Routes>
    </Suspense>
  </ErrorBoundary>
)

export default App
