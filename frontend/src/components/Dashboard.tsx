import { useEffect, useState } from 'react'
import type { Decision, RunSummary } from '../api'
import { getRun, getRuns } from '../api'
import { UploadPanel } from './UploadPanel'
import { Badge, decisionLabel, decisionTone, formatTime, runTone } from './StatusBadge'

type Row = { run: RunSummary; decision: Decision | null }

function Stat({ label, value, tone }: { label: string; value: number; tone: 'gray' | 'green' | 'red' | 'amber' }) {
  const colors = {
    gray: 'text-slate-900',
    green: 'text-emerald-700',
    red: 'text-red-700',
    amber: 'text-amber-700',
  }
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-2 text-2xl font-semibold ${colors[tone]}`}>{value}</p>
    </div>
  )
}

export function Dashboard({ onOpenRun, onUploaded }: {
  onOpenRun: (id: number) => void
  onUploaded: (run: { id: number }) => void
}) {
  const [rows, setRows] = useState<Row[]>([])
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    getRuns()
      .then(async (runs) => {
        const details = await Promise.all(runs.map((run) => getRun(run.id)))
        if (active) {
          setRows(runs.map((run, index) => ({
            run,
            decision: details[index].decisions[0] ?? null,
          })))
        }
      })
      .catch((cause: Error) => { if (active) setError(cause.message) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [])

  const approved = rows.filter((row) => row.decision?.decision === 'APPROVE').length
  const rejected = rows.filter((row) => row.decision?.decision === 'REJECT').length
  const review = rows.filter((row) => row.decision?.decision === 'REVIEW').length

  return (
    <div className="space-y-6">
      <UploadPanel onUploaded={onUploaded} />

      <section>
        <h2 className="mb-3 text-base font-semibold text-slate-900">Overview</h2>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <Stat label="Total runs" value={rows.length} tone="gray" />
          <Stat label="Approved" value={approved} tone="green" />
          <Stat label="Rejected" value={rejected} tone="red" />
          <Stat label="Manual review" value={review} tone="amber" />
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold text-slate-900">Recent runs</h2>
        </div>
        {error && <p className="px-5 py-4 text-sm text-red-700">{error}</p>}
        {loading && <p className="px-5 py-4 text-sm text-slate-500">Loading runs…</p>}
        {!loading && !error && rows.length === 0 && (
          <p className="px-5 py-4 text-sm text-slate-500">No runs yet. Upload an invoice to start.</p>
        )}
        {rows.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs uppercase tracking-wide text-slate-500">
                <tr className="border-b border-slate-200">
                  <th className="px-5 py-3">Run</th>
                  <th className="px-5 py-3">Status</th>
                  <th className="px-5 py-3">Decision</th>
                  <th className="px-5 py-3">Started</th>
                  <th className="px-5 py-3" />
                </tr>
              </thead>
              <tbody>
                {rows.map(({ run, decision }) => (
                  <tr key={run.id} className="border-b border-slate-100 last:border-0">
                    <td className="px-5 py-3 font-medium text-slate-900">#{run.id}</td>
                    <td className="px-5 py-3">
                      <Badge tone={runTone(run.status)}>{run.status}</Badge>
                    </td>
                    <td className="px-5 py-3">
                      {decision
                        ? <Badge tone={decisionTone(decision.decision)}>{decisionLabel(decision.decision)}</Badge>
                        : <span className="text-slate-400">—</span>}
                    </td>
                    <td className="px-5 py-3 text-slate-600">{formatTime(run.started_at)}</td>
                    <td className="px-5 py-3">
                      <button
                        type="button"
                        onClick={() => onOpenRun(run.id)}
                        className="text-sm font-medium text-blue-700 hover:underline"
                      >
                        Open
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
