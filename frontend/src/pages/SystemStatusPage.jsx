import dayjs from 'dayjs'
import { LoaderCircle, Send } from 'lucide-react'
import { useEffect, useState } from 'react'

import { fetchLogs, fetchStatus, healthCheck, sendTestAlert } from '../api/client'
import SectionTitle from '../components/SectionTitle'

const SystemStatusPage = () => {
  const [health, setHealth] = useState(null)
  const [status, setStatus] = useState(null)
  const [logs, setLogs] = useState([])
  const [error, setError] = useState('')
  const [alerting, setAlerting] = useState(false)

  const load = async () => {
    try {
      setError('')
      const [healthData, statusData, logsData] = await Promise.all([
        healthCheck(),
        fetchStatus(),
        fetchLogs(),
      ])
      setHealth(healthData)
      setStatus(statusData)
      setLogs(logsData)
    } catch (err) {
      setError(err?.message || 'Failed to load system status data.')
    }
  }

  useEffect(() => {
    load()
    const timer = setInterval(load, 15000)
    return () => clearInterval(timer)
  }, [])

  const onTestAlert = async () => {
    try {
      setAlerting(true)
      setError('')
      await sendTestAlert()
      await load()
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to send test alert.')
    } finally {
      setAlerting(false)
    }
  }

  return (
    <div className='space-y-4'>
      <SectionTitle
        title='System Status'
        subtitle='Health checks, camera telemetry, and backend system logs.'
        action={
          <button
            type='button'
            onClick={onTestAlert}
            disabled={alerting}
            className='inline-flex items-center gap-2 rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60'
          >
            {alerting ? <LoaderCircle className='animate-spin' size={16} /> : <Send size={16} />}
            Send Test Email
          </button>
        }
      />

      {error ? <div className='card border-red-100 bg-red-50 p-4 text-sm text-alert'>{error}</div> : null}

      <div className='grid grid-cols-1 gap-4 lg:grid-cols-2'>
        <section className='card p-4'>
          <h3 className='font-display text-lg font-semibold'>API Health</h3>
          <div className='mt-3 space-y-2 text-sm text-slate-700'>
            <p>
              Status: <span className={health?.status === 'ok' ? 'font-semibold text-emerald-600' : 'font-semibold text-alert'}>{health?.status || 'unknown'}</span>
            </p>
            <p>Uptime: {Number(health?.uptime_seconds || 0).toFixed(1)} seconds</p>
            <p>Camera Active: {health?.camera_active ? 'Yes' : 'No'}</p>
            <p>Server Time: {health?.timestamp ? dayjs(health.timestamp).format('YYYY-MM-DD HH:mm:ss') : '-'}</p>
          </div>
        </section>

        <section className='card p-4'>
          <h3 className='font-display text-lg font-semibold'>Detection Engine</h3>
          <div className='mt-3 space-y-2 text-sm text-slate-700'>
            <p>Posture: {status?.posture || 'unknown'}</p>
            <p>Body Angle: {Number(status?.body_angle || 0).toFixed(2)}</p>
            <p>Confidence: {Number(status?.confidence_score || 0).toFixed(2)}</p>
            <p>Cooldown Remaining: {Number(status?.cooldown_remaining || 0).toFixed(2)}s</p>
            <p>
              Last Frame Time: {status?.last_frame_time ? dayjs(status.last_frame_time).format('YYYY-MM-DD HH:mm:ss') : 'N/A'}
            </p>
          </div>
        </section>
      </div>

      <section className='card p-4'>
        <h3 className='font-display text-lg font-semibold'>System Logs</h3>
        <div className='mt-3 max-h-[420px] overflow-auto'>
          <table className='min-w-full text-left text-sm'>
            <thead className='bg-slate-50 text-slate-600'>
              <tr>
                <th className='px-3 py-2'>Time</th>
                <th className='px-3 py-2'>Type</th>
                <th className='px-3 py-2'>Message</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((log) => (
                <tr key={log.id} className='border-b border-slate-100'>
                  <td className='px-3 py-2 whitespace-nowrap'>{dayjs(log.timestamp).format('YYYY-MM-DD HH:mm:ss')}</td>
                  <td className='px-3 py-2 font-semibold'>{log.event_type}</td>
                  <td className='px-3 py-2 text-slate-600'>{log.message}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

export default SystemStatusPage
