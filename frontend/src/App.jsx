import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/layout/Layout";
import ProtectedRoute from "./routes/ProtectedRoute";
import DashboardPage from "./pages/DashboardPage";
import { AboutPage, BlogPage, ContactPage, HomePage, LoginPage, NotFoundPage, PostDetailPage, ProjectDetailPage, ProjectsPage } from "./pages/PublicPages";

export default function App() {
  return <Routes><Route element={<Layout />}><Route path="/" element={<HomePage />} /><Route path="/about" element={<AboutPage />} /><Route path="/projects" element={<ProjectsPage />} /><Route path="/projects/:slug" element={<ProjectDetailPage />} /><Route path="/blog" element={<BlogPage />} /><Route path="/blog/:slug" element={<PostDetailPage />} /><Route path="/contact" element={<ContactPage />} /><Route path="/login" element={<LoginPage />} /><Route element={<ProtectedRoute />}><Route path="/dashboard/*" element={<DashboardPage />} /></Route><Route path="/404" element={<NotFoundPage />} /><Route path="*" element={<Navigate to="/404" replace />} /></Route></Routes>;
}
