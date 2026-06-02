import dayjs from 'dayjs'
import { Download } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'

import { API_BASE_URL, fetchEvents, getEventsCsvUrl } from '../api/client'
import SectionTitle from '../components/SectionTitle'

const FallHistoryPage = () => {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [alertSent, setAlertSent] = useState('all')

  const queryParams = useMemo(() => {
    const params = { limit: 300 }
    if (startDate) {
      params.start = dayjs(startDate).startOf('day').toISOString()
    }
    if (endDate) {
      params.end = dayjs(endDate).endOf('day').toISOString()
    }
    if (alertSent === 'true') {
      params.alert_sent = true
    }
    if (alertSent === 'false') {
      params.alert_sent = false
    }
    return params
  }, [startDate, endDate, alertSent])

  const loadEvents = async () => {
    try {
      setError('')
      setLoading(true)
      const data = await fetchEvents(queryParams)
      setEvents(data)
    } catch (err) {
      setError(err?.message || 'Failed to load event history.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadEvents()
  }, [queryParams])

  const csvUrl = getEventsCsvUrl(queryParams)

  return (
    <div className='space-y-4'>
      <SectionTitle
        title='Fall History'
        subtitle='Filter, inspect, and export historical fall events and alert evidence.'
        action={
          <a
            href={csvUrl}
            className='inline-flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white hover:opacity-90'
          >
            <Download size={16} />
            Export CSV
          </a>
        }
      />

      <section className='card p-4'>
        <div className='grid grid-cols-1 gap-3 md:grid-cols-4'>
          <div>
            <label className='mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-500'>Start Date</label>
            <input
              type='date'
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className='w-full rounded-lg border border-slate-200 px-3 py-2 text-sm'
            />
          </div>

          <div>
            <label className='mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-500'>End Date</label>
            <input
              type='date'
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className='w-full rounded-lg border border-slate-200 px-3 py-2 text-sm'
            />
          </div>

          <div>
            <label className='mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-500'>Alert Sent</label>
            <select
              value={alertSent}
              onChange={(e) => setAlertSent(e.target.value)}
              className='w-full rounded-lg border border-slate-200 px-3 py-2 text-sm'
            >
              <option value='all'>All</option>
              <option value='true'>Yes</option>
              <option value='false'>No</option>
            </select>
          </div>

          <div className='flex items-end'>
            <button
              type='button'
              onClick={loadEvents}
              className='w-full rounded-lg border border-slate-300 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100'
            >
              Refresh
            </button>
          </div>
        </div>
      </section>

      {error ? <div className='card border-red-100 bg-red-50 p-4 text-sm text-alert'>{error}</div> : null}

      <section className='card overflow-hidden'>
        <div className='overflow-x-auto'>
          <table className='min-w-full text-left text-sm'>
            <thead className='bg-slate-50 text-slate-600'>
              <tr>
                <th className='px-3 py-3'>ID</th>
                <th className='px-3 py-3'>Timestamp</th>
                <th className='px-3 py-3'>Confidence</th>
                <th className='px-3 py-3'>Alert Sent</th>
                <th className='px-3 py-3'>Notes</th>
                <th className='px-3 py-3'>Evidence</th>
              </tr>
            </thead>
            <tbody>
              {events.map((event) => (
                <tr key={event.id} className='border-b border-slate-100'>
                  <td className='px-3 py-3 font-semibold'>#{event.id}</td>
                  <td className='px-3 py-3'>{dayjs(event.timestamp).format('YYYY-MM-DD HH:mm:ss')}</td>
                  <td className='px-3 py-3'>{Number(event.confidence_score).toFixed(2)}</td>
                  <td className='px-3 py-3'>
                    <span className={event.alert_sent ? 'font-semibold text-emerald-600' : 'text-slate-500'}>
                      {event.alert_sent ? 'Yes' : 'No'}
                    </span>
                  </td>
                  <td className='max-w-xs truncate px-3 py-3 text-slate-600'>{event.notes || '-'}</td>
                  <td className='px-3 py-3'>
                    {event.screenshot_path ? (
                      <a
                        href={`${API_BASE_URL}/${event.screenshot_path}`}
                        target='_blank'
                        rel='noreferrer'
                        className='text-primary underline'
                      >
                        View
                      </a>
                    ) : (
                      <span className='text-slate-400'>None</span>
                    )}
                  </td>
                </tr>
              ))}

              {!loading && events.length === 0 ? (
                <tr>
                  <td colSpan={6} className='px-3 py-6 text-center text-slate-500'>
                    No fall events found for selected filters.
                  </td>
                </tr>
              ) : null}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}

export default FallHistoryPage
