import { NavLink, Routes, Route, Navigate } from 'react-router-dom'
import Navbar from '../components/common/Navbar'
import DashboardPage from './DashboardPage'
import AnalysisPage from './AnalysisPage'
import HistoryPage from './HistoryPage'
import ProfilePage from './ProfilePage'
import AboutPage from './AboutPage'
import Container from '../components/common/Container'

export default function MainLayout() {
  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top_left,_rgba(59,130,246,0.18),_transparent_20%),radial-gradient(circle_at_bottom_right,_rgba(14,165,233,0.14),_transparent_25%),linear-gradient(180deg,#02072d,#041b3f)]">
      <Navbar />
      <Container>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/analysis" element={<AnalysisPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="*" element={<Navigate replace to="/" />} />
        </Routes>
      </Container>
    </div>
  )
}
