import { createContext, useContext, useEffect, useMemo, useRef, useState } from 'react'

import { toWsUrl } from '../api/client'

const AlertContext = createContext(null)

const playAlarm = () => {
  const AudioCtx = window.AudioContext || window.webkitAudioContext
  if (!AudioCtx) {
    return
  }

  const ctx = new AudioCtx()
  const oscillator = ctx.createOscillator()
  const gain = ctx.createGain()

  oscillator.type = 'sine'
  oscillator.frequency.setValueAtTime(820, ctx.currentTime)
  gain.gain.setValueAtTime(0.18, ctx.currentTime)

  oscillator.connect(gain)
  gain.connect(ctx.destination)

  oscillator.start()
  oscillator.stop(ctx.currentTime + 0.35)
}

export const AlertProvider = ({ children }) => {
  const [alerts, setAlerts] = useState([])
  const [liveStatus, setLiveStatus] = useState(null)
  const [socketState, setSocketState] = useState({ alerts: false, status: false })
  const mountedRef = useRef(false)

  useEffect(() => {
    mountedRef.current = true
    const alertsSocket = new WebSocket(toWsUrl('/ws/alerts'))
    const statusSocket = new WebSocket(toWsUrl('/ws/live-status'))

    alertsSocket.onopen = () => {
      if (!mountedRef.current) {
        return
      }
      setSocketState((prev) => ({ ...prev, alerts: true }))
    }
    statusSocket.onopen = () => {
      if (!mountedRef.current) {
        return
      }
      setSocketState((prev) => ({ ...prev, status: true }))
    }

    alertsSocket.onclose = () => {
      if (!mountedRef.current) {
        return
      }
      setSocketState((prev) => ({ ...prev, alerts: false }))
    }
    statusSocket.onclose = () => {
      if (!mountedRef.current) {
        return
      }
      setSocketState((prev) => ({ ...prev, status: false }))
    }

    alertsSocket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data)
        setAlerts((prev) => [payload, ...prev].slice(0, 20))
        playAlarm()
      } catch {
        // Ignore malformed websocket payloads.
      }
    }

    statusSocket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data)
        setLiveStatus(payload)
      } catch {
        // Ignore malformed websocket payloads.
      }
    }

    return () => {
      mountedRef.current = false
      alertsSocket.close()
      statusSocket.close()
    }
  }, [])

  const value = useMemo(
    () => ({
      alerts,
      liveStatus,
      socketState,
      clearAlerts: () => setAlerts([]),
    }),
    [alerts, liveStatus, socketState],
  )

  return <AlertContext.Provider value={value}>{children}</AlertContext.Provider>
}

export const useAlertContext = () => {
  const ctx = useContext(AlertContext)
  if (!ctx) {
    throw new Error('useAlertContext must be used inside AlertProvider')
  }
  return ctx
}
