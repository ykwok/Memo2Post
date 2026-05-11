import { Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/Layout'
import UploadPage from './pages/Upload'
import TranscriptsPage from './pages/Transcripts'
import TranscriptDetailPage from './pages/TranscriptDetail'
import SocialMediaPage from './pages/SocialMedia'
import SkillsPage from './pages/Skills'
import CoursesPage from './pages/Courses'

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/transcripts" replace />} />
        <Route path="/upload" element={<UploadPage />} />
        <Route path="/transcripts" element={<TranscriptsPage />} />
        <Route path="/transcripts/:id" element={<TranscriptDetailPage />} />
        <Route path="/social-media" element={<SocialMediaPage />} />
        <Route path="/skills" element={<SkillsPage />} />
        <Route path="/courses" element={<CoursesPage />} />
      </Routes>
    </Layout>
  )
}
