import { useCallback, useEffect, useState } from 'react'
import { Dashboard } from './components/Dashboard'
import { RunView } from './components/RunView'

type Route = { view: 'dashboard' } | { view: 'run'; id: number }

function parseHash(): Route {
  const match = /^#\/run\/(\d+)$/.exec(window.location.hash)
  return match ? { view: 'run', id: Number(match[1]) } : { view: 'dashboard' }
}

export default function App() {
  const [route, setRoute] = useState<Route>(parseHash)

  useEffect(() => {
    const onHashChange = () => setRoute(parseHash())
    window.addEventListener('hashchange', onHashChange)
    return () => window.removeEventListener('hashchange', onHashChange)
  }, [])

  const openRun = useCallback((id: number) => {
    window.location.hash = `#/run/${id}`
  }, [])
  const goDashboard = useCallback(() => {
    window.location.hash = '#/'
  }, [])

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-4">
          <button type="button" onClick={goDashboard} className="text-left">
            <h1 className="text-lg font-semibold text-slate-900">Invoice Intelligence</h1>
            <p className="text-xs text-slate-500">Vendor invoice processing</p>
          </button>
          <nav className="text-sm">
            <button type="button" onClick={goDashboard} className="font-medium text-blue-700 hover:underline">
              Dashboard
            </button>
          </nav>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-8">
        {route.view === 'dashboard'
          ? <Dashboard onOpenRun={openRun} onUploaded={(run) => openRun(run.id)} />
          : <RunView runId={route.id} onBack={goDashboard} />}
      </main>
    </div>
  )
}
