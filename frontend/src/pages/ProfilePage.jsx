import { useEffect, useState } from 'react'
import SectionTitle from '../components/common/SectionTitle'
import { fetchProfile } from '../services/api'
import { getStoredProfile } from '../services/storage'

const initialProfile = {
  name: 'Anonymous',
  email: 'unknown@example.com',
  phone: 'Not provided',
  joined: 'Unknown'
}

export default function ProfilePage() {
  const [profile, setProfile] = useState(initialProfile)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const stored = getStoredProfile()

    fetchProfile()
      .then((data) => {
        const profileData = data.user || data
        setProfile({
          name: profileData.name || stored.name || 'Anonymous',
          email: profileData.email || stored.email || 'unknown@example.com',
          phone: profileData.phone || stored.phone || 'Not provided',
          joined: profileData.created_at
            ? new Date(profileData.created_at).toLocaleDateString()
            : stored.joined || 'Unknown'
        })
      })
      .catch(() => {
        if (stored.email) {
          setProfile({
            name: stored.name || 'Anonymous',
            email: stored.email,
            phone: stored.phone || 'Not provided',
            joined: stored.joined ? new Date(stored.joined).toLocaleDateString() : 'Unknown'
          })
        }
      })
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="space-y-8 pb-12">
      <SectionTitle title="Profile" description="Your account details and join date for the Deepfake Detection System." />
      <div className="rounded-[2rem] border border-slate-800/50 bg-slate-900/80 p-8 shadow-soft">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="space-y-6 rounded-[1.5rem] bg-slate-950/80 p-6 shadow-inner ring-1 ring-slate-800">
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Name</p>
              <p className="mt-2 text-2xl font-semibold text-white">{profile.name}</p>
            </div>
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Email</p>
              <p className="mt-2 text-lg font-semibold text-slate-200">{profile.email}</p>
            </div>
          </div>
          <div className="space-y-6 rounded-[1.5rem] bg-slate-950/80 p-6 shadow-inner ring-1 ring-slate-800">
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Phone</p>
              <p className="mt-2 text-lg font-semibold text-slate-200">{profile.phone}</p>
            </div>
            <div>
              <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Joined</p>
              <p className="mt-2 text-lg font-semibold text-slate-200">{profile.joined}</p>
            </div>
          </div>
        </div>
        {loading ? (
          <p className="mt-8 text-sm text-slate-400">Loading profile details…</p>
        ) : null}
      </div>
    </div>
  )
}
