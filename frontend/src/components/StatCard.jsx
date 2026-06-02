const StatCard = ({ title, value, subtitle, icon: Icon, tone = 'primary' }) => {
  const toneStyles = {
    primary: 'from-cyan-50 to-white text-primary',
    accent: 'from-emerald-50 to-white text-accent',
    warning: 'from-amber-50 to-white text-warning',
    alert: 'from-red-50 to-white text-alert',
  }

  return (
    <article className={`card bg-gradient-to-br p-4 ${toneStyles[tone] || toneStyles.primary}`}>
      <div className='flex items-start justify-between'>
        <div>
          <p className='text-sm font-medium text-slate-600'>{title}</p>
          <p className='metric-value mt-1'>{value}</p>
          {subtitle ? <p className='mt-1 text-xs text-slate-500'>{subtitle}</p> : null}
        </div>
        {Icon ? (
          <div className='rounded-lg bg-white/70 p-2 shadow-sm'>
            <Icon size={20} />
          </div>
        ) : null}
      </div>
    </article>
  )
}

export default StatCard
