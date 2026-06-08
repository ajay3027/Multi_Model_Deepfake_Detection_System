import { NavLink, useNavigate } from 'react-router-dom'
import { logout } from '../../services/api'
import { clearAuthStorage } from '../../services/storage'

const navItems = [
  { label: 'Dashboard', path: '/' },
  { label: 'Analysis', path: '/analysis' },
  { label: 'History', path: '/history' },
  { label: 'Profile', path: '/profile' },
  { label: 'About', path: '/about' }
]

function NavItem({ path, label }) {
  return (
    <NavLink
      to={path}
      className={({ isActive }) =>
        `rounded-full px-4 py-2 text-sm font-medium transition ${
          isActive
            ? 'bg-gradient-to-r from-cyan-500 to-blue-500 text-white shadow-lg shadow-cyan-500/20'
            : 'text-slate-300 hover:bg-slate-800 hover:text-white'
        }`
      }
    >
      {label}
    </NavLink>
  )
}

export default function Navbar() {
  const navigate = useNavigate()

  const handleSignOut = async () => {
    try {
      await logout()
    } catch {
      // ignore logout errors and clear local auth anyway
    }
    clearAuthStorage()
    navigate('/signin')
  }

  return (
    <header className="border-b border-slate-800 bg-slate-950/90 shadow-sm shadow-slate-950">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
        <div>
          <p className="text-lg font-semibold text-white">Deepfake Detection System</p>
          <p className="text-sm text-slate-400">Analyze and track media authenticity</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <nav className="flex flex-wrap items-center gap-2">{navItems.map((item) => <NavItem key={item.path} {...item} />)}</nav>
          <button
            type="button"
            onClick={handleSignOut}
            className="rounded-full border border-cyan-400/40 bg-cyan-500/10 px-4 py-2 text-sm font-medium text-cyan-200 transition hover:border-cyan-300 hover:bg-cyan-500/15 hover:text-white"
          >
            Sign Out
          </button>
        </div>
      </div>
    </header>
  )
}
