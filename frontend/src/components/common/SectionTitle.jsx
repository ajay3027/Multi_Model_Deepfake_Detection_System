export default function SectionTitle({ title, description }) {
  return (
    <div className="mb-6 flex flex-col gap-2">
      <h2 className="text-2xl font-semibold text-slate-100">{title}</h2>
      <p className="max-w-2xl text-sm text-slate-400">{description}</p>
    </div>
  )
}
