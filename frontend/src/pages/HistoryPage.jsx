import { useEffect, useState } from 'react'
import SectionTitle from '../components/common/SectionTitle'
import { fetchHistory } from '../services/api'
import { getCurrentUserId, getStoredHistory } from '../services/storage'

function formatDate(value) {
  if (!value) return 'Unknown'
  const date = new Date(value)
  return isNaN(date.getTime()) ? value : date.toLocaleString()
}

function normalizeEntry(entry, index) {
  return {
    id: entry.id || entry.detection_id || `H${index + 1}`,
    type: entry.type ? entry.type.charAt(0).toUpperCase() + entry.type.slice(1) : 'Unknown',
    date: formatDate(entry.created_at || entry.timestamp || entry.date),
    score: entry.score != null ? Math.round(entry.score) : entry.confidence_float != null ? Math.round(entry.confidence_float * 100) : entry.confidence || 0,
    result: entry.result || entry.decision || entry.label || 'Unknown',
    fileName: entry.fileName || entry.file_name || entry.filename || 'Unknown'
  }
}

export default function HistoryPage() {
  const [entries, setEntries] = useState([])

  useEffect(() => {
    const localHistory = getStoredHistory(getCurrentUserId()).map(normalizeEntry)

    fetchHistory()
      .then((data) => {
        const apiHistory = Array.isArray(data?.history) ? data.history.map(normalizeEntry) : []
        const combined = [...apiHistory, ...localHistory].slice(0, 50)
        setEntries(combined)
      })
      .catch(() => {
        setEntries(localHistory)
      })
  }, [])

  return (
    <div className="space-y-8 pb-12">
      <SectionTitle title="History" description="Review all past analyses with score, media type and verdict." />
      <div className="grid gap-4 lg:grid-cols-2">
        {entries.length > 0 ? (
          entries.map((entry) => (
            <div key={entry.id} className="rounded-[2rem] border border-slate-800/60 bg-slate-900/80 p-6 shadow-soft ring-1 ring-slate-700">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="text-sm uppercase tracking-[0.2em] text-slate-500">{entry.type}</p>
                  <h3 className="mt-2 text-xl font-semibold text-white">{entry.result}</h3>
                </div>
                <div className="rounded-2xl bg-slate-800 px-3 py-2 text-sm font-semibold text-emerald-300">{entry.score}%</div>
              </div>
              <div className="mt-5 flex flex-wrap gap-3 text-sm text-slate-400">
                <span className="rounded-2xl bg-slate-950/60 px-3 py-2">Date: {entry.date}</span>
                <span className="rounded-2xl bg-slate-950/60 px-3 py-2">File: {entry.fileName}</span>
                <span className="rounded-2xl bg-slate-950/60 px-3 py-2">ID: {entry.id}</span>
              </div>
            </div>
          ))
        ) : (
          <div className="rounded-[2rem] border border-dashed border-slate-700 bg-slate-900/80 p-8 text-slate-400">
            No analysis history found yet. Run an analysis first and return to see recent activity here.
          </div>
        )}
      </div>
    </div>
  )
}
