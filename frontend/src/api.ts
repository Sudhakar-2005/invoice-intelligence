export type RunSummary = {
  id: number
  status: string
  started_at: string
  completed_at: string | null
  current_stage: string | null
  error_message: string | null
}

export type Invoice = {
  id: number
  original_filename: string
  vendor_name: string | null
  invoice_number: string | null
  invoice_date: string | null
  total_amount: string | null
  currency: string | null
  extraction_status: string
}

export type Decision = {
  id: number
  invoice_id: number
  decision: string
  reason: string
  matched_po_id: number | null
  created_at: string
}

export type RunEvent = {
  id: number
  stage: string
  status: string
  message: string
  created_at: string
}

export type RunDetail = RunSummary & {
  invoices: Invoice[]
  decisions: Decision[]
  events: RunEvent[]
}

export type PurchaseOrder = {
  id: number
  po_number: string
  vendor_name: string
  status: string
  currency: string
  total_amount: string
  lines: { id: number; description: string; quantity: string; unit_price: string; line_total: string }[]
}

async function readError(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json()
    if (body && typeof body === 'object' && 'detail' in body) {
      const detail = (body as { detail: unknown }).detail
      if (typeof detail === 'string') return detail
    }
  } catch {
    // response was not JSON
  }
  return `Request failed (HTTP ${response.status})`
}

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(path)
  if (!response.ok) throw new Error(await readError(response))
  return response.json() as Promise<T>
}

export function getRuns(): Promise<RunSummary[]> {
  return getJson<RunSummary[]>('/api/runs')
}

export function getRun(id: number): Promise<RunDetail> {
  return getJson<RunDetail>(`/api/runs/${id}`)
}

export function getPurchaseOrders(): Promise<PurchaseOrder[]> {
  return getJson<PurchaseOrder[]>('/api/purchase-orders')
}

export async function uploadInvoice(file: File): Promise<RunDetail> {
  const form = new FormData()
  form.append('file', file)
  const response = await fetch('/api/invoices', { method: 'POST', body: form })
  if (!response.ok) throw new Error(await readError(response))
  return response.json() as Promise<RunDetail>
}

export function subscribeRunEvents(
  runId: number,
  onEvent: (event: RunEvent) => void,
  onError: (message: string) => void,
  onClose: () => void,
): () => void {
  const source = new EventSource(`/api/runs/${runId}/events/stream`)
  source.addEventListener('stage', (message) => {
    try {
      onEvent(JSON.parse((message as MessageEvent).data) as RunEvent)
    } catch {
      onError('Could not read a processing event.')
    }
  })
  source.addEventListener('error', (message) => {
    if (message instanceof MessageEvent) {
      try {
        const body = JSON.parse(message.data) as { message?: string }
        onError(body.message ?? 'Event stream error.')
      } catch {
        onError('Event stream error.')
      }
    }
  })
  source.onerror = () => {
    source.close()
    onClose()
  }
  return () => source.close()
}
