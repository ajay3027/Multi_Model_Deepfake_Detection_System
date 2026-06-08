import SectionTitle from '../components/common/SectionTitle'

export default function AboutPage() {
  return (
    <div className="space-y-8 pb-12">
      <SectionTitle title="About the system" description="Discover how the Deepfake Detection System protects your media workflow with fast verification and clear verdicts." />
      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div className="rounded-[2rem] border border-slate-800/70 bg-slate-950/80 p-8 shadow-soft ring-1 ring-slate-800">
          <div className="flex items-center gap-4 rounded-[1.5rem] bg-cyan-500/10 p-5 text-cyan-200">
            <span className="text-4xl">🛡️</span>
            <div>
              <h3 className="text-xl font-semibold text-white">Built for trust and clarity</h3>
              <p className="mt-2 text-sm text-slate-300">Verify images, videos, audio, and documents using a modern dashboard with transparent scoring and clear labels.</p>
            </div>
          </div>

          <div className="mt-8 space-y-6 text-slate-300">
            <div>
              <h4 className="text-lg font-semibold text-white">What it does</h4>
              <p className="mt-3 leading-7 text-slate-400">
                This app helps you identify potentially manipulated media by assigning a score from Real to Fake. The interface is designed to make each result easy to read and understand.
              </p>
            </div>
            <div>
              <h4 className="text-lg font-semibold text-white">Why use it</h4>
              <ul className="mt-3 space-y-2 text-slate-400">
                <li>✅ Quick media verification for teams and individuals</li>
                <li>📊 Clear dashboard charts for trends and outcome split</li>
                <li>📁 History tracking with analysis records</li>
                <li>🔒 Secure sign-in and profile management</li>
              </ul>
            </div>
          </div>
        </div>
        <div className="space-y-6">
          <div className="rounded-[2rem] border border-slate-800/70 bg-slate-950/80 p-6 shadow-soft ring-1 ring-slate-800">
            <h3 className="text-xl font-semibold text-white">Score Guide</h3>
            <div className="mt-4 space-y-3 text-sm text-slate-300">
              <p>0–20% → Real ✅</p>
              <p>21–40% → Mostly Real 👍</p>
              <p>41–60% → Not Sure 🤔</p>
              <p>61–80% → Suspicious ⚠️</p>
              <p>81–100% → Fake 🚨</p>
            </div>
          </div>
          <div className="rounded-[2rem] border border-slate-800/70 bg-slate-950/80 p-6 shadow-soft ring-1 ring-slate-800">
            <h3 className="text-xl font-semibold text-white">How to read results</h3>
            <p className="mt-4 text-slate-400 leading-7">
              If the score is low, the content is likely real. If the score is high, the content is more likely to be fake or manipulated. Use the line and pie charts to understand patterns across multiple checks.
            </p>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-[2rem] border border-slate-800/70 bg-slate-950/80 p-8 shadow-soft ring-1 ring-slate-800">
          <h3 className="text-2xl font-semibold text-white">How to use the website</h3>
          <ol className="mt-6 space-y-4 text-slate-300">
            <li className="flex gap-4">
              <span className="text-cyan-400">1.</span>
              <div>
                <p className="font-semibold text-white">Sign in or create an account</p>
                <p className="mt-1 text-slate-400">Access history, dashboard analytics, and secure upload features after signing in.</p>
              </div>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">2.</span>
              <div>
                <p className="font-semibold text-white">Choose a media type</p>
                <p className="mt-1 text-slate-400">Select video, image, audio, or document analysis depending on what you want to verify.</p>
              </div>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">3.</span>
              <div>
                <p className="font-semibold text-white">Upload your file</p>
                <p className="mt-1 text-slate-400">Use the upload form to add a file and start analysis instantly.</p>
              </div>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">4.</span>
              <div>
                <p className="font-semibold text-white">Review the score and verdict</p>
                <p className="mt-1 text-slate-400">See a score from Real to Fake with a confidence percentage and category label.</p>
              </div>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">5.</span>
              <div>
                <p className="font-semibold text-white">Track history and trends</p>
                <p className="mt-1 text-slate-400">View past uploads and dashboard analytics to spot patterns over time.</p>
              </div>
            </li>
          </ol>
        </div>

        <div className="rounded-[2rem] border border-slate-800/70 bg-slate-950/80 p-8 shadow-soft ring-1 ring-slate-800">
          <h3 className="text-2xl font-semibold text-white">Key features</h3>
          <ul className="mt-6 space-y-4 text-slate-300">
            <li className="flex gap-4">
              <span className="text-cyan-400">•</span>
              <p>Multi-format detection for video, image, audio, and documents.</p>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">•</span>
              <p>Easy-to-understand fake score categories from Real to Fake.</p>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">•</span>
              <p>Personalized history with uploaded filename tracking.</p>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">•</span>
              <p>Dashboard charts for category breakdown and trend analysis.</p>
            </li>
            <li className="flex gap-4">
              <span className="text-cyan-400">•</span>
              <p>Secure authentication and user-specific data isolation.</p>
            </li>
          </ul>
        </div>
      </div>
    </div>
  )
}
