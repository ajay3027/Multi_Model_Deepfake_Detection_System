import { Pie } from 'react-chartjs-2'
import { Chart as ChartJS, ArcElement, Tooltip } from 'chart.js'

ChartJS.register(ArcElement, Tooltip)

export default function PieChart({ data }) {
  const chartData = {
    labels: ['Real', 'Mostly Real', 'Not Sure', 'Suspicious', 'Fake'],
    datasets: [
      {
        data: data.values,
        backgroundColor: ['#22c55e', '#84cc16', '#f59e0b', '#f97316', '#ef4444'],
        borderWidth: 0
      }
    ]
  }

  return (
    <div className="rounded-3xl border border-slate-800/70 bg-slate-950/80 p-5 shadow-soft">
      <h3 className="text-base font-semibold text-white">🧭 Category split</h3>
      <p className="mt-2 text-sm text-slate-400">This pie chart shows the share of each result category.</p>
      <div className="mt-6">
        <Pie data={chartData} options={{ responsive: true, plugins: { legend: { position: 'bottom', labels: { color: '#cbd5e1' } } }, maintainAspectRatio: false }} />
      </div>
    </div>
  )
}
