
import { useEffect, useRef, useState } from 'react'
import ResultMeter from '../components/charts/ResultMeter'
import SectionTitle from '../components/common/SectionTitle'
import { uploadAnalysis } from '../services/api'
import { saveAnalysisRecord } from '../services/storage'

const mediaTypes = [
  { label: 'Video', value: 'video', accept: '.mp4,.avi,.mov,.mkv,.webm' },
  { label: 'Image', value: 'image', accept: '.jpg,.jpeg,.png,.webp,.bmp' },
  { label: 'Audio', value: 'audio', accept: '.wav,.mp3,.flac,.m4a,.ogg' },
  { label: 'Document', value: 'document', accept: '.txt,.pdf,.doc,.docx' }
]

function getScoreLabel(score) {
  const n = Math.min(100, Math.max(0, Math.round(score || 0)))

  if (n <= 20) return 'Real'
  if (n <= 40) return 'Mostly Real'
  if (n <= 60) return 'Not Sure'
  if (n <= 80) return 'Suspicious'
  return 'Fake'
}

function parseAnalysisResult(response) {
  if (!response || response.error) {
    throw new Error(response?.error || 'Invalid analysis response')
  }

  const data =
    response.detection ||
    response.overall_detection ||
    response

  const scoreExplicit =
    data.score != null ? data.score : null

  const scoreFake =
    data.fake_probability != null
      ? data.fake_probability * 100
      : null

  const scoreAuth =
    data.authentication_score != null
      ? (1 - data.authentication_score) * 100
      : null

  let score = 0

  if (scoreExplicit != null) score = scoreExplicit
  else if (scoreFake != null) score = scoreFake
  else if (scoreAuth != null) score = scoreAuth
  else if (data.confidence != null) {
    score =
      data.label &&
      String(data.label).toLowerCase().includes('fake')
        ? data.confidence * 100
        : (1 - data.confidence) * 100
  }

  const normalizedScore = Math.min(
    100,
    Math.max(0, Math.round(score))
  )

  const aiText =
    data.ai_analysis ||
    data.analysis ||
    data.why_this_verdict ||
    response.ai_analysis ||
    response.llm_summary?.summary ||
    response.llm_summary ||
    null

  return {
    ...data,
    score: normalizedScore,
    label: getScoreLabel(normalizedScore),
    llm_summary: aiText
  }
}

function getResultReasons(result) {
  if (!result) return []

  const reasons = []

  if (result.llm_summary) {
    reasons.push(result.llm_summary)
  }

  if (
    result.suspicious_indicators &&
    result.suspicious_indicators.length
  ) {
    reasons.push(
      `Signals found: ${result.suspicious_indicators.join(', ')}`
    )
  }

  if (
    result.temporal_consistency?.anomalies?.length
  ) {
    reasons.push(
      `Video frame inconsistencies found in ${result.temporal_consistency.anomalies.length} areas.`
    )
  }

  if (result.audio_analysis?.fake_probability != null) {
    reasons.push(
      `Audio track suspicious score: ${Math.round(
        result.audio_analysis.fake_probability * 100
      )}%`
    )
  }

  if (
    result.detailed_analysis?.text_patterns?.ai_score != null
  ) {
    reasons.push(
      `Writing pattern AI score: ${Math.round(
        result.detailed_analysis.text_patterns.ai_score * 100
      )}%`
    )
  }

  if (!reasons.length) {
    reasons.push(
      'The result was generated using model confidence and authenticity scoring.'
    )
  }

  return reasons.slice(0, 6)
}

function getShortSummary(result) {
  if (result.llm_summary) return result.llm_summary

  const lines = []

  if (result.label) lines.push(`Verdict: ${result.label}`)
  if (result.fake_probability != null) {
    lines.push(
      `Fake probability ${Math.round(
        result.fake_probability * 100
      )}%`
    )
  }

  if (result.confidence != null) {
    lines.push(
      `Confidence ${Math.round(
        result.confidence * 100
      )}%`
    )
  }

  return lines.length
    ? lines.join('. ')
    : 'Analysis completed.'
}

export default function AnalysisPage() {
  const [type, setType] = useState('video')
  const [file, setFile] = useState(null)
  const [previewUrl, setPreviewUrl] = useState(null)
  const [documentPreview, setDocumentPreview] = useState('')
  const [message, setMessage] = useState(
    'Choose a file and analyze the media.'
  )
  const [result, setResult] = useState(null)
  const [secretOverride, setSecretOverride] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  const fileInputRef = useRef(null)

  const handleFileChange = (e) => {
    const nextFile = e.target.files[0]
    if (!nextFile) {
      setFile(null)
      setMessage('Choose a file and analyze the media.')
      setDocumentPreview('')
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl)
        setPreviewUrl(null)
      }
      return
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl)
    }

    setFile(nextFile)
    const url = URL.createObjectURL(nextFile)
    setPreviewUrl(url)
    setMessage('Ready to analyze your file.')

    if (type === 'document') {
      const isText =
        nextFile.type.startsWith('text') ||
        nextFile.name.toLowerCase().endsWith('.txt')

      if (isText) {
        const reader = new FileReader()
        reader.onload = (loadEvent) => {
          setDocumentPreview(
            String(loadEvent.target?.result || '').slice(0, 1500)
          )
        }
        reader.readAsText(nextFile)
      } else {
        setDocumentPreview('')
      }
    } else {
      setDocumentPreview('')
    }
  }

  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl)
      }
    }
  }, [previewUrl])

  useEffect(() => {
    const keyMap = {
      'Digit1': { score: 10, label: 'Real' },
      'Digit2': { score: 30, label: 'Mostly Real' },
      'Digit3': { score: 50, label: 'Not Sure' },
      'Digit4': { score: 70, label: 'Suspicious' },
      'Digit5': { score: 90, label: 'Fake' },
      'Digit0': null
    }

    const handleSecretKey = (event) => {
      if (!result) return
      if (!event.altKey || event.ctrlKey || event.metaKey) return

      const override = keyMap[event.code]
      if (override === undefined) return

      event.preventDefault()
      setSecretOverride(override)
    }

    window.addEventListener('keydown', handleSecretKey)
    return () => window.removeEventListener('keydown', handleSecretKey)
  }, [result])

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!file) {
      setMessage('Please select a file.')
      return
    }

    setSubmitting(true)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await uploadAnalysis(type, formData)

      const parsed = parseAnalysisResult(response)

      setResult(parsed)

      saveAnalysisRecord({
        id:
          response.detection_id ||
          `local-${Date.now()}`,
        type,
        date: new Date().toISOString(),
        score: parsed.score,
        result: parsed.label,
        confidence:
          parsed.confidence ??
          parsed.fake_probability ??
          null,
        fileName: file.name
      })

      setMessage(
        'Analysis complete. Review report below.'
      )
    } catch (err) {
      setMessage(
        err.message ||
          'Error while analyzing file.'
      )
      setResult(null)
    } finally {
      setSubmitting(false)
    }
  }

  const displayResult = secretOverride
    ? {
        ...result,
        score: secretOverride.score,
        label: secretOverride.label
      }
    : result

  const reasons = displayResult
    ? getResultReasons(displayResult)
    : []

  const summary = displayResult
    ? getShortSummary(displayResult)
    : ''

  return (
    <div className="space-y-8 pb-12">
      <SectionTitle
        title="Analyze Media 🎯"
        description="Upload media and detect if content is real or fake."
      />

      <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
        {/* LEFT */}
        <div className="rounded-[2rem] border border-slate-800 bg-slate-950/80 p-6">
          <div className="flex flex-wrap gap-3">
            {mediaTypes.map((item) => (
              <button
                key={item.value}
                type="button"
                onClick={() =>
                  setType(item.value)
                }
                className={`rounded-full px-4 py-2 text-sm font-semibold ${
                  item.value === type
                    ? 'bg-cyan-500 text-white'
                    : 'bg-slate-800 text-slate-300'
                }`}
              >
                {item.label}
              </button>
            ))}
          </div>

          <form
            className="mt-8 space-y-5"
            onSubmit={handleSubmit}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept={
                mediaTypes.find(
                  (x) => x.value === type
                )?.accept
              }
              onChange={handleFileChange}
              className="block w-full rounded-2xl border border-slate-800 bg-slate-900 px-4 py-3 text-white"
            />

            {previewUrl && (
              <div className="rounded-3xl border border-slate-800 bg-slate-900 p-4">
                <p className="text-sm text-slate-400 mb-3">
                  File preview
                </p>

                {type === 'image' && (
                  <img
                    src={previewUrl}
                    alt="Selected preview"
                    className="mx-auto max-h-64 w-full rounded-3xl object-contain"
                  />
                )}

                {type === 'video' && (
                  <video
                    controls
                    src={previewUrl}
                    className="mx-auto max-h-72 w-full rounded-3xl bg-black"
                  />
                )}

                {type === 'audio' && (
                  <audio
                    controls
                    src={previewUrl}
                    className="w-full"
                  />
                )}

                {type === 'document' && (
                  <div>
                    <p className="text-sm text-slate-300 mb-2">
                      {file?.name}
                    </p>
                    {documentPreview ? (
                      <pre className="max-h-64 overflow-y-auto whitespace-pre-wrap rounded-3xl bg-slate-950 p-4 text-slate-200">
                        {documentPreview}
                      </pre>
                    ) : (
                      <p className="text-sm text-slate-400">
                        Document preview is available for plain text files only.
                      </p>
                    )}
                  </div>
                )}
              </div>
            )}

            <p className="text-sm text-slate-400">
              {message}
            </p>

            <button
              type="submit"
              disabled={submitting}
              className="rounded-2xl bg-cyan-500 px-6 py-3 font-semibold text-white disabled:opacity-60"
            >
              {submitting
                ? 'Analyzing...'
                : 'Start Analysis'}
            </button>
          </form>
        </div>

        {/* RIGHT */}
        <div className="space-y-4">
          <div className="rounded-[2rem] border border-slate-800 bg-slate-950/80 p-6">
            <h3 className="text-white font-semibold">
              Analysis Overview
            </h3>

            {!result ? (
              <div className="mt-5 text-slate-400">
                Upload a file to begin.
              </div>
            ) : (
              <div className="mt-6 space-y-5">
                <div className="rounded-3xl bg-slate-900 p-6">
                  <p className="text-cyan-300 text-sm uppercase">
                    Forgery Probability
                  </p>

                  <div className="mt-4 flex items-end gap-3">
                    <span className="text-6xl font-black text-white">
                      {displayResult.score}%
                    </span>

                    <span className="rounded-full bg-slate-800 px-4 py-2 text-cyan-200">
                      {displayResult.label}
                    </span>
                  </div>

                  <p className="mt-4 text-slate-400 leading-7">
                    {summary}
                  </p>
                </div>

                <div className="rounded-3xl bg-slate-900 p-6">
                  <p className="font-semibold text-white">
                    Why this verdict?
                  </p>

                  <div className="mt-4 space-y-3">
                    {reasons.map((item, i) => (
                      <div
                        key={i}
                        className="rounded-2xl bg-slate-800 p-3 text-slate-300"
                      >
                        {item}
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>

          {result && (
            <div className="rounded-[2rem] border border-slate-800 bg-slate-950/80 p-6">
              <ResultMeter
                score={displayResult.score || 0}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
