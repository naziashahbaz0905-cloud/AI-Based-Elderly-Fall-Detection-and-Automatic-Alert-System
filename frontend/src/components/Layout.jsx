import { ActivitySquare, AlertTriangle, Camera, ClipboardList, HeartPulse } from 'lucide-react'
import { NavLink } from 'react-router-dom'

import { useAlertContext } from '../context/AlertContext'

const navigation = [
  { label: 'Dashboard', path: '/dashboard', icon: HeartPulse },
  { label: 'Live Monitoring', path: '/live-monitoring', icon: Camera },
  { label: 'Fall History', path: '/fall-history', icon: ClipboardList },
  { label: 'System Status', path: '/system-status', icon: ActivitySquare },
]

const LinkItem = ({ item }) => {
  const Icon = item.icon

  return (
    <NavLink
      to={item.path}
      className={({ isActive }) =>
        `flex items-center gap-3 rounded-xl px-3 py-2 transition ${
          isActive
            ? 'bg-primary text-white shadow-md'
            : 'text-slate-700 hover:bg-slate-100 hover:text-ink'
        }`
      }
    >
      <Icon size={18} />
      <span className='font-medium'>{item.label}</span>
    </NavLink>
  )
}

const AlertToasts = () => {
  const { alerts } = useAlertContext()
  if (!alerts.length) {
    return null
  }

  return (
    <div className='fixed right-4 top-4 z-50 space-y-2'>
      {alerts.slice(0, 3).map((alert, idx) => (
        <div key={`${alert.event_id}-${idx}`} className='max-w-sm rounded-xl border border-red-200 bg-red-50 p-3 shadow-lg'>
          <p className='flex items-center gap-2 font-semibold text-alert'>
            <AlertTriangle size={16} />
            Fall Alert Triggered
          </p>
          <p className='mt-1 text-sm text-red-800'>
            Event #{alert.event_id} | confidence {Number(alert.confidence_score).toFixed(2)}
          </p>
        </div>
      ))}
    </div>
  )
}

const Layout = ({ children }) => {
  const { socketState } = useAlertContext()

  return (
    <div className='min-h-screen text-ink'>
      <AlertToasts />

      <div className='mx-auto flex w-full max-w-7xl flex-col gap-4 px-4 py-4 lg:flex-row lg:py-8'>
        <aside className='card h-fit w-full p-4 lg:sticky lg:top-8 lg:w-72'>
          <h1 className='font-display text-xl font-bold text-ink'>CareGuard AI</h1>
          <p className='mt-1 text-sm text-slate-600'>
            Elderly fall detection and automatic emergency alerting.
          </p>

          <nav className='mt-4 space-y-2'>
            {navigation.map((item) => (
              <LinkItem key={item.path} item={item} />
            ))}
          </nav>

          <div className='mt-6 rounded-xl border border-slate-100 bg-slate-50 p-3'>
            <p className='text-xs font-semibold uppercase tracking-wide text-slate-500'>Realtime Channels</p>
            <p className='mt-2 text-sm text-slate-700'>
              Alerts: <span className={socketState.alerts ? 'text-emerald-600' : 'text-alert'}>{socketState.alerts ? 'Connected' : 'Disconnected'}</span>
            </p>
            <p className='text-sm text-slate-700'>
              Status: <span className={socketState.status ? 'text-emerald-600' : 'text-alert'}>{socketState.status ? 'Connected' : 'Disconnected'}</span>
            </p>
          </div>
        </aside>

        <main className='w-full'>{children}</main>
      </div>
    </div>
  )
}

export default Layout
