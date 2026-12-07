import { useRef, useState } from 'react'
import type { ChangeEvent, FormEvent } from 'react'
import type { RunDetail } from '../api'
import { uploadInvoice } from '../api'

export function UploadPanel({ onUploaded }: { onUploaded: (run: RunDetail) => void }) {
  const [file, setFile] = useState<File | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  function choose(event: ChangeEvent<HTMLInputElement>) {
    const selected = event.target.files?.[0] ?? null
    setError('')
    if (!selected) {
      setFile(null)
      return
    }
    if (!selected.name.toLowerCase().endsWith('.pdf')) {
      setFile(null)
      setError('Only PDF files are accepted.')
      if (inputRef.current) inputRef.current.value = ''
      return
    }
    if (selected.size === 0) {
      setFile(null)
      setError('The selected file is empty.')
      if (inputRef.current) inputRef.current.value = ''
      return
    }
    setFile(selected)
  }

  async function submit(event: FormEvent) {
    event.preventDefault()
    if (!file || busy) return
    setBusy(true)
    setError('')
    try {
      const run = await uploadInvoice(file)
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      onUploaded(run)
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Upload failed.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-base font-semibold text-slate-900">Process an invoice</h2>
      <p className="mt-1 text-sm text-slate-500">Upload a vendor invoice PDF to get a reasoned decision.</p>
      <form className="mt-4 flex flex-wrap items-center gap-3" onSubmit={submit}>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          onChange={choose}
          className="block w-full max-w-sm text-sm text-slate-700 file:mr-3 file:rounded-md file:border-0 file:bg-slate-900 file:px-3 file:py-2 file:text-sm file:font-medium file:text-white"
        />
        <button
          type="submit"
          disabled={!file || busy}
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white disabled:cursor-not-allowed disabled:bg-slate-300"
        >
          {busy ? 'Processing…' : 'Process invoice'}
        </button>
      </form>
      {file && <p className="mt-2 text-xs text-slate-500">Selected: {file.name}</p>}
      {error && <p className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
    </section>
  )
}
