import { AlertTriangle, Bell, ShieldCheck, Signal } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import dayjs from 'dayjs'

import { fetchEvents, fetchStats } from '../api/client'
import SectionTitle from '../components/SectionTitle'
import StatCard from '../components/StatCard'
import { useAlertContext } from '../context/AlertContext'

const DashboardPage = () => {
  const [stats, setStats] = useState(null)
  const [recentEvents, setRecentEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const { alerts, liveStatus } = useAlertContext()

  const loadDashboard = async () => {
    try {
      setError('')
      const [statsData, eventsData] = await Promise.all([
        fetchStats(),
        fetchEvents({ limit: 12 }),
      ])
      setStats(statsData)
      setRecentEvents(eventsData)
    } catch (err) {
      setError(err?.message || 'Failed to load dashboard data.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
    const timer = setInterval(loadDashboard, 10000)
    return () => clearInterval(timer)
  }, [])

  const chartData = useMemo(
    () =>
      [...recentEvents]
        .reverse()
        .map((event) => ({
          time: dayjs(event.timestamp).format('HH:mm:ss'),
          confidence: Number(event.confidence_score.toFixed(2)),
        })),
    [recentEvents],
  )

  return (
    <div className='space-y-4'>
      <SectionTitle
        title='Dashboard'
        subtitle='Realtime overview of detected events, confidence trends, and monitoring status.'
      />

      {error ? <div className='card border-red-100 bg-red-50 p-4 text-sm text-alert'>{error}</div> : null}

      <div className='grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4'>
        <StatCard
          title='Total Falls'
          value={loading ? '...' : stats?.total_falls ?? 0}
          subtitle='All-time detected events'
          icon={AlertTriangle}
          tone='alert'
        />
        <StatCard
          title='Alerts Sent'
          value={loading ? '...' : stats?.alerts_sent ?? 0}
          subtitle='Email notifications delivered'
          icon={Bell}
          tone='warning'
        />
        <StatCard
          title='Average Confidence'
          value={loading ? '...' : (stats?.avg_confidence ?? 0).toFixed(2)}
          subtitle='Rule engine confidence score'
          icon={Signal}
          tone='primary'
        />
        <StatCard
          title='Falls Today'
          value={loading ? '...' : stats?.falls_today ?? 0}
          subtitle='Detected since midnight'
          icon={ShieldCheck}
          tone='accent'
        />
      </div>

      <div className='grid grid-cols-1 gap-4 xl:grid-cols-3'>
        <section className='card p-4 xl:col-span-2'>
          <h3 className='font-display text-lg font-semibold'>Confidence Trend</h3>
          <p className='text-sm text-slate-600'>Recent fall-event confidence values over time.</p>
          <div className='mt-4 h-72'>
            <ResponsiveContainer width='100%' height='100%'>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray='4 4' stroke='#e2e8f0' />
                <XAxis dataKey='time' tick={{ fill: '#475569', fontSize: 12 }} />
                <YAxis domain={[0, 1]} tick={{ fill: '#475569', fontSize: 12 }} />
                <Tooltip />
                <Line type='monotone' dataKey='confidence' stroke='#167F8A' strokeWidth={3} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className='card p-4'>
          <h3 className='font-display text-lg font-semibold'>Live Status</h3>
          <div className='mt-3 space-y-2 text-sm text-slate-700'>
            <p>
              Camera: <span className={liveStatus?.camera_active ? 'text-emerald-600' : 'text-alert'}>{liveStatus?.camera_active ? 'Active' : 'Inactive'}</span>
            </p>
            <p>Person Visible: {liveStatus?.person_visible ? 'Yes' : 'No'}</p>
            <p>Posture: {liveStatus?.posture || 'unknown'}</p>
            <p>Body Angle: {Number(liveStatus?.body_angle || 0).toFixed(1)}</p>
            <p>Motion Velocity: {Number(liveStatus?.motion_velocity || 0).toFixed(4)}</p>
          </div>

          <div className='mt-4 rounded-xl border border-slate-100 bg-slate-50 p-3'>
            <p className='text-xs font-semibold uppercase tracking-wide text-slate-500'>Realtime Alerts</p>
            <p className='mt-1 text-2xl font-display font-bold text-alert'>{alerts.length}</p>
            <p className='text-xs text-slate-500'>Cached in current browser session</p>
          </div>
        </section>
      </div>

      <section className='card p-4'>
        <h3 className='font-display text-lg font-semibold'>Recent Events</h3>
        <div className='mt-3 overflow-x-auto'>
          <table className='min-w-full text-left text-sm'>
            <thead>
              <tr className='border-b border-slate-200 text-slate-500'>
                <th className='px-3 py-2'>ID</th>
                <th className='px-3 py-2'>Time</th>
                <th className='px-3 py-2'>Confidence</th>
                <th className='px-3 py-2'>Alert Sent</th>
              </tr>
            </thead>
            <tbody>
              {recentEvents.map((event) => (
                <tr key={event.id} className='border-b border-slate-100'>
                  <td className='px-3 py-2 font-semibold'>#{event.id}</td>
                  <td className='px-3 py-2'>{dayjs(event.timestamp).format('YYYY-MM-DD HH:mm:ss')}</td>
                  <td className='px-3 py-2'>{Number(event.confidence_score).toFixed(2)}</td>
                  <td className='px-3 py-2'>
                    <span className={event.alert_sent ? 'text-emerald-600' : 'text-slate-500'}>
                      {event.alert_sent ? 'Yes' : 'No'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

export default DashboardPage
