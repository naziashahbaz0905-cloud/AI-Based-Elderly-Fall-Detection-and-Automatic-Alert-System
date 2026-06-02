import { Expand, Shrink } from 'lucide-react'
import { useRef, useState } from 'react'

const LiveFeedCard = ({ streamUrl, title = 'Live Processed Feed' }) => {
  const [isFullscreen, setIsFullscreen] = useState(false)
  const wrapperRef = useRef(null)

  const toggleFullscreen = async () => {
    if (!wrapperRef.current) {
      return
    }

    if (!document.fullscreenElement) {
      await wrapperRef.current.requestFullscreen()
      setIsFullscreen(true)
    } else {
      await document.exitFullscreen()
      setIsFullscreen(false)
    }
  }

  return (
    <section ref={wrapperRef} className='card p-4'>
      <div className='mb-3 flex items-center justify-between'>
        <h3 className='font-display text-lg font-semibold text-ink'>{title}</h3>
        <button
          type='button'
          onClick={toggleFullscreen}
          className='inline-flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-1.5 text-sm text-slate-700 hover:bg-slate-100'
        >
          {isFullscreen ? <Shrink size={16} /> : <Expand size={16} />}
          {isFullscreen ? 'Exit Fullscreen' : 'Fullscreen'}
        </button>
      </div>

      <div className='overflow-hidden rounded-xl border border-slate-100 bg-slate-950'>
        <img
          src={streamUrl}
          alt='Live monitoring stream'
          className='h-full max-h-[70vh] w-full object-contain'
        />
      </div>
    </section>
  )
}

export default LiveFeedCard
