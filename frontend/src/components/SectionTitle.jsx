const SectionTitle = ({ title, subtitle, action }) => {
  return (
    <div className='mb-4 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between'>
      <div>
        <h2 className='font-display text-2xl font-bold text-ink'>{title}</h2>
        {subtitle ? <p className='mt-1 text-sm text-slate-600'>{subtitle}</p> : null}
      </div>
      {action || null}
    </div>
  )
}

export default SectionTitle
