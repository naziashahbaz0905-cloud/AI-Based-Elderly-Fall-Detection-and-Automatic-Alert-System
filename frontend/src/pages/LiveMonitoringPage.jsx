import dayjs from 'dayjs'

import { API_BASE_URL } from '../api/client'
import LiveFeedCard from '../components/LiveFeedCard'
import SectionTitle from '../components/SectionTitle'
import { useAlertContext } from '../context/AlertContext'

const LiveMonitoringPage = () => {
  const { liveStatus, alerts } = useAlertContext()
  const latestAlert = alerts[0]

  const streamUrl = `${API_BASE_URL}/stream`
  const postureIsRisky = liveStatus?.posture === 'horizontal' && Number(liveStatus?.confidence_score || 0) >= 0.5

  return (
    <div className='space-y-4'>
      <SectionTitle
        title='Live Monitoring'
        subtitle='Realtime webcam stream with pose overlay and fall-risk telemetry.'
      />

      {postureIsRisky ? (
        <div className='card border-red-200 bg-red-50 p-4 text-sm text-alert'>
          Warning: near-horizontal posture detected. Confidence {Number(liveStatus?.confidence_score || 0).toFixed(2)}
        </div>
      ) : null}

      <LiveFeedCard streamUrl={streamUrl} title='Realtime Processed Camera Feed' />

      <div className='grid grid-cols-1 gap-4 lg:grid-cols-3'>
        <section className='card p-4 lg:col-span-2'>
          <h3 className='font-display text-lg font-semibold'>Current Detection Metrics</h3>
          <div className='mt-3 grid grid-cols-2 gap-3 text-sm sm:grid-cols-3'>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Camera</p>
              <p className={liveStatus?.camera_active ? 'font-semibold text-emerald-600' : 'font-semibold text-alert'}>
                {liveStatus?.camera_active ? 'Active' : 'Inactive'}
              </p>
            </div>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Person</p>
              <p className='font-semibold'>{liveStatus?.person_visible ? 'Visible' : 'Not visible'}</p>
            </div>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Posture</p>
              <p className='font-semibold uppercase'>{liveStatus?.posture || 'unknown'}</p>
            </div>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Body Angle</p>
              <p className='font-semibold'>{Number(liveStatus?.body_angle || 0).toFixed(2)}</p>
            </div>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Motion Velocity</p>
              <p className='font-semibold'>{Number(liveStatus?.motion_velocity || 0).toFixed(4)}</p>
            </div>
            <div className='rounded-xl bg-slate-50 p-3'>
              <p className='text-slate-500'>Head Drop Velocity</p>
              <p className='font-semibold'>{Number(liveStatus?.head_drop_velocity || 0).toFixed(4)}</p>
            </div>
          </div>
        </section>

        <section className='card p-4'>
          <h3 className='font-display text-lg font-semibold'>Latest Alert</h3>
          {latestAlert ? (
            <div className='mt-3 space-y-2 text-sm'>
              <p>
                Event ID: <span className='font-semibold'>#{latestAlert.event_id}</span>
              </p>
              <p>
                Confidence: <span className='font-semibold'>{Number(latestAlert.confidence_score).toFixed(2)}</span>
              </p>
              <p>{dayjs(latestAlert.timestamp).format('YYYY-MM-DD HH:mm:ss')}</p>
              {latestAlert.screenshot_url ? (
                <img
                  src={`${API_BASE_URL}${latestAlert.screenshot_url}`}
                  alt='Latest alert evidence'
                  className='mt-2 rounded-lg border border-slate-200'
                />
              ) : null}
            </div>
          ) : (
            <p className='mt-3 text-sm text-slate-600'>No alerts received yet in this session.</p>
          )}
        </section>
      </div>
    </div>
  )
}

export default LiveMonitoringPage
