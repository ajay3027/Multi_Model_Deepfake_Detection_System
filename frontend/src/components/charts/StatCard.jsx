export default function StatCard({ title, value, trend, accent }) {
  return (
    <div className="rounded-3xl border border-slate-200 bg-white p-5 shadow-soft">
      <div className="text-sm uppercase tracking-[0.18em] text-slate-500">{title}</div>
      <div className="mt-4 flex items-end justify-between gap-4">
        <div>
          <p className="text-3xl font-semibold text-slate-900">{value}</p>
          {trend ? <p className="mt-1 text-sm text-slate-500">{trend}</p> : null}
        </div>
        <div className={`rounded-full px-3 py-1 text-xs font-semibold ${accent}`}>{accent === 'bg-green-100 text-emerald-700' ? 'Stable' : 'Trending'}</div>
      </div>
    </div>
  )
}
