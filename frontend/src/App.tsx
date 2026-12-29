import { Route, Routes } from "react-router";
import { Layout } from "./components/Layout";
import { AuditPage } from "./pages/AuditPage";
import { CasePage } from "./pages/CasePage";
import { CasesPage } from "./pages/CasesPage";
import { ClosePage } from "./pages/ClosePage";
import { DashboardPage } from "./pages/DashboardPage";
import { EvidenceListPage } from "./pages/EvidenceListPage";
import { EvidencePage } from "./pages/EvidencePage";
import { HandoversPage } from "./pages/HandoversPage";
import { LoginPage } from "./pages/LoginPage";
import { NamePage, PasswordForgottenPage, PasswordResetPage, VerifyEmailPage } from "./pages/AccountPages";
import { NewCasePage } from "./pages/NewCasePage";
import { NotFoundPage } from "./pages/NotFoundPage";
import { NotificationsPage } from "./pages/NotificationsPage";
import { OrganizationPage } from "./pages/OrganizationPage";
import { ProfilePage } from "./pages/ProfilePage";
import { RegisterPage } from "./pages/RegisterPage";
import { ReviewReportPage } from "./pages/ReviewReportPage";
import { SignUpPage } from "./pages/SignUpPage";
import { UsersPage } from "./pages/UsersPage";
import { WriteReportPage } from "./pages/WriteReportPage";

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/signup" element={<SignUpPage />} />
      <Route path="/name" element={<NamePage />} />
      <Route path="/verify-email/:key" element={<VerifyEmailPage />} />
      <Route path="/password/reset" element={<PasswordForgottenPage />} />
      <Route path="/password/reset/:key" element={<PasswordResetPage />} />
      <Route element={<Layout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/cases" element={<CasesPage />} />
        <Route path="/cases/new" element={<NewCasePage />} />
        <Route path="/cases/:id" element={<CasePage />} />
        <Route path="/cases/:id/register" element={<RegisterPage />} />
        <Route path="/cases/:id/report" element={<WriteReportPage />} />
        <Route path="/cases/:id/close" element={<ClosePage />} />
        <Route path="/evidence" element={<EvidenceListPage />} />
        <Route path="/exhibits/:id" element={<EvidencePage />} />
        <Route path="/handovers" element={<HandoversPage />} />
        <Route path="/reports/:id/review" element={<ReviewReportPage />} />
        <Route path="/users" element={<UsersPage />} />
        <Route path="/audit" element={<AuditPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/organization" element={<OrganizationPage />} />
        <Route path="/notifications" element={<NotificationsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
