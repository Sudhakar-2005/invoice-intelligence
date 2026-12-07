import type { ReactNode } from 'react'

type Tone = 'green' | 'red' | 'amber' | 'gray' | 'blue'

const TONES: Record<Tone, string> = {
  green: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
  red: 'bg-red-50 text-red-700 ring-red-200',
  amber: 'bg-amber-50 text-amber-700 ring-amber-200',
  gray: 'bg-slate-100 text-slate-600 ring-slate-200',
  blue: 'bg-blue-50 text-blue-700 ring-blue-200',
}

export function Badge({ tone, children }: { tone: Tone; children: ReactNode }) {
  return (
    <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset ${TONES[tone]}`}>
      {children}
    </span>
  )
}

export function runTone(status: string): Tone {
  if (status === 'completed') return 'green'
  if (status === 'failed') return 'red'
  if (status === 'processing') return 'amber'
  return 'gray'
}

export function decisionTone(decision: string): Tone {
  if (decision === 'APPROVE') return 'green'
  if (decision === 'REJECT') return 'red'
  if (decision === 'REVIEW') return 'amber'
  return 'gray'
}

export function decisionLabel(decision: string): string {
  if (decision === 'APPROVE') return 'Approved'
  if (decision === 'REJECT') return 'Rejected'
  if (decision === 'REVIEW') return 'Manual review'
  return decision
}

export function eventTone(status: string): Tone {
  if (status === 'ok' || status === 'approve') return 'green'
  if (status === 'failed' || status === 'reject') return 'red'
  if (status === 'review') return 'amber'
  return 'blue'
}

export function formatTime(iso: string | null): string {
  if (!iso) return '—'
  const date = new Date(iso)
  return Number.isNaN(date.getTime()) ? iso : date.toLocaleString()
}
