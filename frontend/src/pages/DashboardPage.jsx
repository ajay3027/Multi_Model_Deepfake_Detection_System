import { useEffect, useState } from 'react'
import StatCard from '../components/charts/StatCard'
import TrendChart from '../components/charts/TrendChart'
import PieChart from '../components/charts/PieChart'
import ResultMeter from '../components/charts/ResultMeter'
import { fetchDashboard } from '../services/api'
import { getCurrentUserId, getStoredHistory } from '../services/storage'

const CATEGORY_LABELS = ['Real', 'Mostly Real', 'Not Sure', 'Suspicious', 'Fake']
const CATEGORY_COLORS = ['#22c55e', '#84cc16', '#f59e0b', '#f97316', '#ef4444']

const mockDashboard = {
  stats: CATEGORY_LABELS.map((label) => ({ title: label, value: '0', trend: 'Awaiting data', accent: 'bg-slate-800 text-slate-100' })),
  categories: { labels: CATEGORY_LABELS, values: [0, 0, 0, 0, 0] },
  lastScore: 0
}

function getCategoryIndex(result) {
  if (!result) return -1
  const value = result.toString().toLowerCase()
  if (value.includes('mostly real')) return 1
  if (value.includes('not sure')) return 2
  if (value.includes('suspicious')) return 3
  if (value.includes('fake')) return 4
  if (value.includes('real')) return 0
  return -1
}

function buildDashboardFromHistory(history) {
  const total = history.length
  const counts = CATEGORY_LABELS.map(() => 0)

  history.forEach((item) => {
    const index = getCategoryIndex(item.result || item.label || item.decision)
    if (index >= 0) counts[index] += 1
  })

  const values = counts.map((count) => (total ? Math.round((count / total) * 100) : 0))
  const lastScore = history[0]?.score ?? 0

  return {
    stats: CATEGORY_LABELS.map((label, index) => ({
      title: label,
      value: `${counts[index]}/${total}`,
      trend: 'Count out of total',
      accent: 'bg-slate-800 text-slate-100'
    })),
    categories: { labels: CATEGORY_LABELS, values },
    lastScore
  }
}

export default function DashboardPage() {
  const [dashboard, setDashboard] = useState(mockDashboard)

  useEffect(() => {
    const storedHistory = getStoredHistory(getCurrentUserId()).map((item, index) => ({
      ...item,
      id: item.id || `H${index + 1}`,
      result: item.result || item.decision || item.label,
      score: item.score != null ? item.score : item.confidence_float != null ? Math.round(item.confidence_float * 100) : item.confidence || 0
    }))

    fetchDashboard()
      .then((data) => {
        const total = data.total || 0
        const real = data.real || 0
        const fake = data.fake || 0
        const realPct = total ? Math.round((real / total) * 100) : 0
        const fakePct = total ? Math.round((fake / total) * 100) : 0

        if (total > 0) {
          const categories = Array.isArray(data.categories?.values)
            ? data.categories
            : { labels: CATEGORY_LABELS, values: [0, 0, 0, 0, 0] }

          const isPercentage = categories.values.every((value) => typeof value === 'number' && value <= 100)
          const counts = categories.values.map((value) =>
            isPercentage ? Math.round((value / 100) * total) : Number(value) || 0
          )

          setDashboard({
            stats: CATEGORY_LABELS.map((label, index) => ({
              title: label,
              value: `${counts[index]}/${total}`,
              trend: 'Live count',
              accent: 'bg-slate-800 text-slate-100'
            })),
            categories,
            lastScore: data.lastScore ?? mockDashboard.lastScore
          })
        } else if (storedHistory.length > 0) {
          setDashboard(buildDashboardFromHistory(storedHistory))
        }
      })
      .catch(() => {
        if (storedHistory.length > 0) {
          setDashboard(buildDashboardFromHistory(storedHistory))
        }
      })
  }, [])

  return (
    <div className="space-y-8 pb-12">
      <div className="rounded-[2rem] border border-slate-800/60 bg-slate-950/80 p-8 shadow-soft ring-1 ring-slate-800">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="text-3xl font-semibold text-white">📊 Dashboard overview</h1>
            <p className="mt-2 max-w-2xl text-sm text-slate-400">
              Live analysis metrics and outcome distribution for recent deepfake checks.
            </p>
          </div>
          <div className="rounded-3xl bg-slate-900/80 px-4 py-3 text-sm text-slate-300 shadow-inner">Live performance data</div>
        </div>
      </div>

      <div className="grid gap-4 xl:grid-cols-[repeat(3,minmax(0,1fr))]">
        {dashboard.stats.map((stat) => (
          <StatCard key={stat.title} {...stat} />
        ))}
      </div>

      

      <div className="grid gap-4 xl:grid-cols-[2fr_1fr]">
        <TrendChart data={dashboard.categories} />
        <div className="space-y-4">
          <PieChart data={dashboard.categories} />
          <ResultMeter score={dashboard.lastScore} />
        </div>
      </div>
    </div>
  )
}
