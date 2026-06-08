import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { signup } from '../services/api'
import { saveStoredProfile } from '../services/storage'

const initialState = { name: '', email: '', phone: '', password: '' }

export default function SignUpPage() {
  const [form, setForm] = useState(initialState)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleChange = (event) => {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!form.name || !form.email || !form.phone || !form.password) {
      setError('All fields are required.')
      return
    }

    setLoading(true)
    try {
      const response = await signup(form)
      localStorage.setItem('dfs_token', response.token || `token_${response.user_id || '1'}`)
      saveStoredProfile({
        name: form.name,
        email: form.email,
        phone: form.phone,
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
      <div className="w-full max-w-xl rounded-[2rem] border border-white/10 bg-slate-900/95 p-10 shadow-soft">
        <h1 className="text-3xl font-semibold">Create your account</h1>
        <p className="mt-3 text-slate-300">Secure access to the Deepfake Detection System.</p>
        <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
          <div className="space-y-4 rounded-3xl bg-slate-950/90 p-5">
            <label className="block text-sm text-slate-300">Name</label>
            <input
              name="name"
              value={form.name}
              onChange={handleChange}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="Jane Doe"
            />
            <label className="block text-sm text-slate-300">Email</label>
            <input
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="jane@example.com"
            />
            <label className="block text-sm text-slate-300">Phone Number</label>
            <input
              name="phone"
              value={form.phone}
              onChange={handleChange}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="(123) 456-7890"
            />
            <label className="block text-sm text-slate-300">Password</label>
            <input
              type="password"
              name="password"
              value={form.password}
              onChange={handleChange}
              className="w-full rounded-2xl bg-slate-900 px-4 py-3 text-slate-100"
              placeholder="Enter a secure password"
            />
          </div>
          {error && <div className="rounded-2xl bg-rose-500/10 px-4 py-3 text-sm text-rose-200">{error}</div>}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-2xl bg-cyan-500 px-5 py-3 text-sm font-semibold text-slate-950 shadow-lg shadow-cyan-500/20 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-70"
          >
            {loading ? 'Creating account...' : 'Sign Up'}
          </button>
        </form>
        <p className="mt-6 text-center text-sm text-slate-400">
          Already have an account?{' '}
          <Link to="/signin" className="font-semibold text-cyan-300 hover:text-cyan-100">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  )
}
