import { Bar } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip)

export default function TrendChart({ data }) {
  const chartData = {
    labels: ['Real', 'Mostly Real', 'Not Sure', 'Suspicious', 'Fake'],
    datasets: [
      {
        label: 'Result percentage',
        data: data.values,
        backgroundColor: ['#22c55e', '#84cc16', '#f59e0b', '#f97316', '#ef4444'],
        borderRadius: 12,
        borderSkipped: false,
        maxBarThickness: 48
      }
    ]
  }

  return (
    <div className="rounded-3xl border border-slate-800/70 bg-slate-950/80 p-5 shadow-soft">
      <h3 className="text-base font-semibold text-white">📊 Result distribution</h3>
      <p className="mt-2 text-sm text-slate-400">Each bar shows the percentage of results in the corresponding category.</p>
      <div className="mt-6">
        <Bar
          data={chartData}
          options={{
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false },
              tooltip: { backgroundColor: '#111827', titleColor: '#fff', bodyColor: '#d1d5db' }
            },
            scales: {
              x: {
                ticks: { color: '#cbd5e1' },
                grid: { display: false }
              },
              y: {
                ticks: {
                  color: '#cbd5e1',
                  stepSize: 10,
                  callback: (val) => `${val}%`
                },
                grid: { color: '#334155' },
                beginAtZero: true,
                max: 100
              }
            }
          }}
          height={260}
        />
      </div>
    </div>
  )
}
