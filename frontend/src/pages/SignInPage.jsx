import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { signin } from '../services/api'
import { saveStoredProfile } from '../services/storage'

export default function SignInPage() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!email || !password) {
      setError('Please enter both email and password.')
      return
    }

    setLoading(true)
    try {
      const response = await signin({ email, password })
      localStorage.setItem('dfs_token', response.token || `token_${response.user?.id || '1'}`)

      saveStoredProfile({
        name: response.user?.name || email.split('@')[0],
        email: response.user?.email || email,
        phone: response.user?.phone || 'Not provided',
        joined: new Date().toISOString()
      })

      navigate('/')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid min-h-screen place-items-center bg-[radial-gradient(circle_at_top_left,_rgba(59,130,246,0.18),_transparent_20%),radial-gradient(circle_at_bottom_right,_rgba(14,165,233,0.14),_transparent_25%),linear-gradient(180deg,#02072d,#041b3f)] px-4 py-12 text-white">
      <div className="w-full max-w-md rounded-[2rem] border border-white/10 bg-slate-900/95 p-10 shadow-soft">
        <h1 className="text-3xl font-semibold">Welcome back</h1>
        <p className="mt-3 text-slate-300">Log in to continue using the Deepfake Detection dashboard.</p>
        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <div className="space-y-4 rounded-3xl bg-slate-950/90 p-5">
            <label className="block text-sm text-slate-300">Email</label>
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="jane@example.com"
            />
            <label className="block text-sm text-slate-300">Password</label>
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="Enter your password"
            />
          </div>
          {error && <div className="rounded-2xl bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div>}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-2xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 shadow-lg shadow-cyan-500/20 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-70"
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
        <p className="mt-6 text-center text-sm text-slate-400">
          New here?{' '}
          <Link to="/signup" className="font-semibold text-cyan-300 hover:text-cyan-100">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  )
}
