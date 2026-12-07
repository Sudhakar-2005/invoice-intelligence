import { useEffect, useState } from 'react'
import type { PurchaseOrder, RunDetail, RunEvent } from '../api'
import { getPurchaseOrders, getRun, subscribeRunEvents } from '../api'
import { Badge, decisionLabel, decisionTone, eventTone, formatTime, runTone } from './StatusBadge'

function Field({ label, value }: { label: string; value: string | null }) {
  return (
    <div>
      <dt className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</dt>
      <dd className="mt-1 text-sm text-slate-900">{value || '—'}</dd>
    </div>
  )
}

export function RunView({ runId, onBack }: { runId: number; onBack: () => void }) {
  const [run, setRun] = useState<RunDetail | null>(null)
  const [events, setEvents] = useState<RunEvent[]>([])
  const [purchaseOrders, setPurchaseOrders] = useState<PurchaseOrder[]>([])
  const [streamState, setStreamState] = useState<'open' | 'closed'>('open')
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    Promise.all([getRun(runId), getPurchaseOrders()])
      .then(([detail, orders]) => {
        if (!active) return
        setRun(detail)
        setPurchaseOrders(orders)
        setEvents(detail.events)
      })
      .catch((cause: Error) => { if (active) setError(cause.message) })

    const close = subscribeRunEvents(
      runId,
      (event) => {
        if (!active) return
        setEvents((current) => current.some((item) => item.id === event.id)
          ? current
          : [...current, event].sort((a, b) => a.id - b.id))
      },
      (message) => { if (active) setError(message) },
      () => {
        if (!active) return
        setStreamState('closed')
        getRun(runId).then((detail) => { if (active) setRun(detail) }).catch(() => {})
      },
    )
    return () => { active = false; close() }
  }, [runId])

  if (error) {
    return (
      <div className="rounded-xl border border-red-200 bg-white p-5">
        <p className="text-sm text-red-700">{error}</p>
        <button type="button" onClick={onBack} className="mt-3 text-sm font-medium text-blue-700 hover:underline">
          Back to dashboard
        </button>
      </div>
    )
  }
  if (!run) return <p className="text-sm text-slate-500">Loading run #{runId}…</p>

  const decision = run.decisions[0] ?? null
  const invoice = run.invoices[0] ?? null
  const matchedPo = purchaseOrders.find((po) => po.id === decision?.matched_po_id)
  const isLive = run.status === 'processing' && streamState === 'open'

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <button type="button" onClick={onBack} className="text-sm font-medium text-blue-700 hover:underline">
            ← Dashboard
          </button>
          <h1 className="mt-2 text-2xl font-semibold text-slate-900">Processing run #{run.id}</h1>
          <p className="mt-1 text-sm text-slate-500">
            Started {formatTime(run.started_at)} · Completed {formatTime(run.completed_at)}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {isLive && <Badge tone="amber">Live</Badge>}
          <Badge tone={runTone(run.status)}>{run.status}</Badge>
        </div>
      </div>

      {run.error_message && (
        <p className="rounded-md bg-red-50 px-4 py-3 text-sm text-red-700">{run.error_message}</p>
      )}

      {decision && (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="text-base font-semibold text-slate-900">Decision</h2>
            <Badge tone={decisionTone(decision.decision)}>{decisionLabel(decision.decision)}</Badge>
            <span className="text-xs text-slate-500">{formatTime(decision.created_at)}</span>
          </div>
          <p className="mt-3 text-sm leading-relaxed text-slate-700">{decision.reason}</p>
          {matchedPo && (
            <div className="mt-4 rounded-lg bg-slate-50 p-4">
              <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Matched purchase order</p>
              <p className="mt-1 text-sm font-medium text-slate-900">
                {matchedPo.po_number} · {matchedPo.vendor_name}
              </p>
              <p className="mt-1 text-sm text-slate-600">
                {matchedPo.currency} {matchedPo.total_amount} · status {matchedPo.status}
              </p>
            </div>
          )}
        </section>
      )}

      {invoice && (
        <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-base font-semibold text-slate-900">Invoice details</h2>
          <dl className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-3">
            <Field label="File" value={invoice.original_filename} />
            <Field label="Vendor" value={invoice.vendor_name} />
            <Field label="Invoice number" value={invoice.invoice_number} />
            <Field label="Invoice date" value={invoice.invoice_date} />
            <Field label="Total" value={invoice.total_amount ? `${invoice.currency ?? ''} ${invoice.total_amount}` : null} />
            <Field label="Extraction" value={invoice.extraction_status} />
          </dl>
        </section>
      )}

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-4">
          <h2 className="text-base font-semibold text-slate-900">Processing stages</h2>
          <p className="mt-1 text-xs text-slate-500">
            {streamState === 'open' ? 'Receiving stored stage events' : 'All stored events displayed'}
          </p>
        </div>
        {events.length === 0 && <p className="px-5 py-4 text-sm text-slate-500">No events recorded.</p>}
        <ol className="divide-y divide-slate-100">
          {events.map((event) => (
            <li key={event.id} className="flex flex-wrap items-start gap-3 px-5 py-3">
              <div className="w-32 shrink-0">
                <Badge tone={eventTone(event.status)}>{event.stage}</Badge>
              </div>
              <div className="min-w-0 flex-1">
                <p className="text-sm text-slate-700">{event.message}</p>
                <p className="mt-0.5 text-xs text-slate-400">{formatTime(event.created_at)}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
