const SCORE_LABELS = [
  { max: 20, label: 'Real', color: 'bg-emerald-500' },
  { max: 40, label: 'Mostly Real', color: 'bg-lime-500' },
  { max: 60, label: 'Not Sure', color: 'bg-amber-500' },
  { max: 80, label: 'Suspicious', color: 'bg-orange-500' },
  { max: 100, label: 'Fake', color: 'bg-red-500' }
]

function getScoreStatus(score) {
  const normalized = Math.min(100, Math.max(0, score))
  return SCORE_LABELS.find((item) => normalized <= item.max) || SCORE_LABELS[SCORE_LABELS.length - 1]
}

export default function ResultMeter({ score }) {
  const status = getScoreStatus(score)
  const normalized = Math.min(100, Math.max(0, score))

  return (
    <div className="rounded-[1.75rem] border border-slate-800/70 bg-slate-900/80 p-4 shadow-soft">
      <div className="flex items-center justify-between gap-4 text-sm text-slate-300">
        <span className="font-medium">Recent Score</span>
        <span className={`rounded-full px-3 py-1 text-xs font-semibold text-white ${status.color}`}>{status.label}</span>
      </div>
      <div className="mt-4 h-3 overflow-hidden rounded-full bg-slate-800">
        <div className={`h-full ${status.color}`} style={{ width: `${normalized}%` }} />
      </div>
      <div className="mt-4 grid gap-2 text-[12px] text-slate-400">
        <p className="font-medium text-slate-200">Score guide</p>
        <p>0–20% → Real</p>
        <p>21–40% → Mostly Real</p>
        <p>41–60% → Not Sure</p>
        <p>61–80% → Suspicious</p>
        <p>81–100% → Fake</p>
      </div>
    </div>
  )
}
