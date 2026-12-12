import { useEffect, useState } from 'react'

const columns = [
  { key: 's_no', label: 'S.No' },
  { key: 'month', label: 'Month' },
  { key: 'amount_normal', label: 'Amount - Not Lifted' },
  { key: 'amount_lifted', label: 'Amount - Lifted' },
  { key: 'amount_you_get', label: 'Amount You Get' },
  { key: 'who_lifted', label: 'Who Lifted' },
]

const money = (value) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value)

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem('noha_access_token') || sessionStorage.getItem('noha_access_token'))
  const [view, setView] = useState('login')
  const [name, setName] = useState('')
  const [phone, setPhone] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [remember, setRemember] = useState(false)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState(null)
  const [currentUser, setCurrentUser] = useState(null)
  const [chits, setChits] = useState([])
  const [schedule, setSchedule] = useState([])
  const [permissions, setPermissions] = useState([])
  const [selectedChitId, setSelectedChitId] = useState(() => localStorage.getItem('noha_selected_chit') || sessionStorage.getItem('noha_selected_chit') || '')
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [editingRow, setEditingRow] = useState(null)

  const authHeaders = token ? { Authorization: `Bearer ${token}` } : {}

  useEffect(() => {
    if (!token) { setCurrentUser(null); return }
    fetch('/api/auth/me', { headers: authHeaders }).then((r) => r.ok && r.json()).then((user) => user && setCurrentUser(user)).catch(() => {})
  }, [token])

  useEffect(() => {
    if (!token) return
    fetch('/api/chits?status=open', { headers: authHeaders }).then((r) => r.ok ? r.json() : []).then((items) => {
      setChits(items)
      if (!selectedChitId && items.length) setSelectedChitId(String(items[0].id))
    }).catch(() => setChits([]))
  }, [token])

  useEffect(() => {
    if (!token || !selectedChitId) return
    fetch(`/api/chits/${selectedChitId}/schedule`, { headers: authHeaders }).then((r) => r.ok ? r.json() : []).then(setSchedule).catch(() => setSchedule([]))
    fetch(`/api/chits/${selectedChitId}/permissions`, { headers: authHeaders }).then((r) => r.ok ? r.json() : []).then(setPermissions).catch(() => setPermissions([]))
  }, [token, selectedChitId])

  async function login(event) {
    event.preventDefault(); setLoading(true); setMessage(null)
    try {
      const response = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ phone, password }) })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Unable to sign in')
      if (remember) localStorage.setItem('noha_access_token', data.access_token)
      else sessionStorage.setItem('noha_access_token', data.access_token)
      setToken(data.access_token); setPassword('')
    } catch (error) { setMessage({ type: 'error', text: error.message }) }
    finally { setLoading(false) }
  }

  async function register(event) {
    event.preventDefault(); setLoading(true); setMessage(null)
    try {
      const response = await fetch('/api/auth/register', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, phone, password }) })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Unable to register')
      setMessage({ type: 'success', text: 'Registration successful. Please sign in.' }); setView('login'); setName(''); setPassword('')
    } catch (error) { setMessage({ type: 'error', text: error.message }) }
    finally { setLoading(false) }
  }

  async function updatePermission(key, memberCanView) {
    const response = await fetch(`/api/chits/${selectedChitId}/permissions/${key}`, { method: 'PUT', headers: { 'Content-Type': 'application/json', ...authHeaders }, body: JSON.stringify({ member_can_view: memberCanView }) })
    if (response.ok) {
      const updated = await response.json()
      setPermissions((items) => {
        if (!items.some((item) => item.column_key === key)) return [...items, updated]
        return items.map((item) => item.column_key === key ? updated : item)
      })
    }
  }

  async function saveChit(event) {
    event.preventDefault(); const form = new FormData(event.currentTarget)
    const payload = { name: form.get('name'), code: form.get('code'), total_value: Number(form.get('total_value')), duration_months: Number(form.get('duration_months')), member_limit: Number(form.get('member_limit')), monthly_contribution: Number(form.get('monthly_contribution')), lifecycle_status: form.get('lifecycle_status') }
    const response = await fetch(`/api/chits/${selectedChitId}`, { method: 'PUT', headers: { 'Content-Type': 'application/json', ...authHeaders }, body: JSON.stringify(payload) })
    if (response.ok) { const updated = await response.json(); setChits((items) => items.map((item) => item.id === updated.id ? updated : item)) }
  }

  async function saveRow(event) {
    event.preventDefault(); const form = new FormData(event.currentTarget)
    const payload = { month_name: form.get('month_name'), amount_normal: Number(form.get('amount_normal')), amount_lifted: Number(form.get('amount_lifted')), amount_you_get: Number(form.get('amount_you_get')), lifted_by: form.get('lifted_by') || '', status: form.get('status') }
    const response = await fetch(`/api/chits/${selectedChitId}/schedule/${editingRow.period}`, { method: 'PUT', headers: { 'Content-Type': 'application/json', ...authHeaders }, body: JSON.stringify(payload) })
    if (response.ok) { const updated = await response.json(); setSchedule((items) => items.map((item) => item.period === updated.period ? updated : item)); setEditingRow(null) }
  }

  function logout() { localStorage.removeItem('noha_access_token'); sessionStorage.removeItem('noha_access_token'); localStorage.removeItem('noha_selected_chit'); sessionStorage.removeItem('noha_selected_chit'); setToken(null); setSelectedChitId(''); setSettingsOpen(false) }

  const selected = chits.find((item) => String(item.id) === String(selectedChitId))
  const admin = currentUser?.user_type === 'admin'
  const canView = (key, fallback = true) =>
    permissions.find((item) => item.column_key === key)?.member_can_view ?? fallback

  if (token) return (
    <main className="home-page">
      <header className="home-header"><div className="home-brand"><img src="/ncf-logo.svg" alt="NCF" /><span className="brand-name"><span>Noha</span><span>Chit Funds</span><strong>NCF</strong></span></div><button className="logout-button" onClick={logout}>Sign out</button></header>
      <div className="home-content">
        <div className="home-title-row"><div><p className="home-eyebrow">DASHBOARD</p><h1>Welcome back</h1></div><div className="chit-selector"><label htmlFor="chit-select">Select chit</label><div className="select-wrap"><select id="chit-select" value={selectedChitId} onChange={(event) => { setSelectedChitId(event.target.value); localStorage.setItem('noha_selected_chit', event.target.value) }}>{chits.map((chit) => <option key={chit.id} value={chit.id}>{chit.name} ({money(chit.total_value).replace(/\.00$/, '')})</option>)}</select></div></div></div>

        {selected && (
          <section className="chit-summary selected-chit-card" aria-label="Selected chit summary">
            <div className="selected-chit-main">
              <div className="selected-chit-icon" aria-hidden="true">₹</div>
              <div>
                <p>Selected chit</p>
                <h2>{selected.name}</h2>
                <span className={`lifecycle-badge ${selected.lifecycle_status}`}>{selected.lifecycle_status}</span>
              </div>
            </div>

            <div className="selected-chit-meta">
              <div className="summary-value">
                <p>Chit value</p>
                <strong>{money(selected.total_value)}</strong>
              </div>
              <div className="summary-duration">
                <p>Duration</p>
                <strong>{selected.duration_months} months</strong>
              </div>
              {admin && (
                <button type="button" className="card-settings-button" onClick={() => setSettingsOpen(true)} aria-label="Chit settings">
                  <svg viewBox="0 0 24 24"><path d="M12 15.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7Z"/><path d="M12 2v3M12 19v3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M2 12h3M19 12h3M4.9 19.1l2.1-2.1M17 7l2.1-2.1"/></svg>
                </button>
              )}
            </div>
          </section>
        )}

        {selected && <section className="schedule-section"><div className="schedule-heading"><div><p className="home-eyebrow">MONTHLY TABLE</p><div className="schedule-title-line"><h2>{selected.name} - {money(selected.total_value)}</h2><span className={`lifecycle-badge ${selected.lifecycle_status}`}>{selected.lifecycle_status}</span></div></div><span>{selected.duration_months} months</span></div>
          <div className="schedule-table-wrap"><table className="schedule-table"><thead><tr>{canView('s_no') && <th>S.no</th>}{canView('month') && <th>Month</th>}{canView('amount_normal') && <th>Amount to Pay (Not Lifted)</th>}{canView('amount_lifted') && <th>Amount to Pay (Lifted)</th>}{canView('amount_you_get') && <th>Amount You Will Get</th>}{canView('who_lifted', false) && <th>Who Lifted</th>}</tr></thead><tbody>{schedule.map((row) => <tr key={row.period} className={admin ? 'editable-schedule-row' : ''} onClick={() => admin && (setSettingsOpen(true), setEditingRow(row))}>{canView('s_no') && <td data-label="S.No">{row.period}</td>}{canView('month') && <td data-label="Month">{row.month_name}</td>}{canView('amount_normal') && <td data-label="Not Lifted">{money(row.amount_normal)}</td>}{canView('amount_lifted') && <td data-label="Lifted">{money(row.amount_lifted)}</td>}{canView('amount_you_get') && <td data-label="Amount You Get">{money(row.amount_you_get)}</td>}{canView('who_lifted', false) && <td data-label="Who Lifted">{row.lifted_by || '-'}</td>}</tr>)}</tbody></table></div>
        </section>}

        {settingsOpen && admin && selected && <div className="settings-overlay" role="dialog"><div className="settings-modal"><div className="settings-modal-header"><div><p>ADMIN SETTINGS</p><h2>{selected.name}</h2></div><button type="button" className="modal-close" onClick={() => { setSettingsOpen(false); setEditingRow(null) }}>×</button></div>
          <div className="settings-section"><div className="settings-section-heading"><p>Chit details</p><strong>Edit chit information</strong></div><form className="chit-edit-form" onSubmit={saveChit}><label>Chit name<input name="name" defaultValue={selected.name} /></label><label>Chit code<input name="code" defaultValue={selected.code} /></label><label>Total value<input name="total_value" type="number" defaultValue={selected.total_value} /></label><label>Duration (months)<input name="duration_months" type="number" defaultValue={selected.duration_months} /></label><label>Member limit<input name="member_limit" type="number" defaultValue={selected.member_limit} /></label><label>Monthly contribution<input name="monthly_contribution" type="number" defaultValue={selected.monthly_contribution} /></label><label>Status<select name="lifecycle_status" defaultValue={selected.lifecycle_status}><option value="new">New</option><option value="running">Running</option><option value="completed">Completed</option></select></label><button className="settings-save-button">Save details</button></form></div>
          <div className="settings-section"><div className="settings-section-heading"><p>Member visibility</p><strong>Schedule columns</strong></div><div className="permission-grid">{columns.map(({ key, label }) => { const visible = permissions.find((item) => item.column_key === key)?.member_can_view ?? (key !== 'who_lifted'); return <label className="permission-toggle permission-item" key={key}><span className="permission-label">{label}</span><input type="checkbox" checked={visible} onChange={(event) => updatePermission(key, event.target.checked)} /><span className="toggle-track" /><b>{visible ? 'Visible' : 'Hidden'}</b></label> })}</div></div>
          <div className="settings-section"><div className="settings-section-heading"><p>Schedule data</p><strong>Edit monthly row</strong></div>{editingRow ? <form className="row-edit-form" onSubmit={saveRow}><label>Month<input name="month_name" defaultValue={editingRow.month_name} /></label><label>Not Lifted Amount<input name="amount_normal" type="number" defaultValue={editingRow.amount_normal} /></label><label>Lifted Amount<input name="amount_lifted" type="number" defaultValue={editingRow.amount_lifted} /></label><label>Amount You Get<input name="amount_you_get" type="number" defaultValue={editingRow.amount_you_get} /></label><label>Who Lifted<input name="lifted_by" defaultValue={editingRow.lifted_by} /></label><label>Status<select name="status" defaultValue={editingRow.status}><option value="new">New</option><option value="running">Running</option><option value="completed">Completed</option></select></label><button className="settings-save-button">Save row</button><button type="button" className="settings-cancel-button" onClick={() => setEditingRow(null)}>Cancel</button></form> : <button type="button" className="settings-row-button" onClick={() => schedule.length && setEditingRow(schedule[0])}>Select or tap a schedule row</button>}</div>
        </div></div>}
      </div>
    </main>
  )

  return <main className="login-page"><section className="brand-panel"><img className="brand-logo" src="/ncf-logo.svg" alt="NCF" /><div className="brand-copy"><p className="eyebrow"><span>Noha Chit Funds</span> · <strong>NCF</strong></p><h1>Grow your savings.<br />Together.</h1><p className="brand-description">A simpler way to manage your chit groups, contributions, and payouts in one place.</p></div></section><section className="form-panel"><div className="mobile-brand"><img src="/ncf-logo.svg" alt="NCF" /><span>NOHA CHIT FUNDS <strong>NCF</strong></span></div><div className="login-card"><header><p className="welcome">{view === 'login' ? 'Welcome back' : 'Join NCF'}</p><h2>{view === 'login' ? 'Sign in to your account' : 'Create your account'}</h2></header>{message && <div className={`notice ${message.type}`}>{message.text}</div>}{view === 'register' ? <form onSubmit={register}><label>Full name</label><div className="input-wrap"><input type="text" value={name} onChange={(event) => setName(event.target.value)} required /></div><label>Mobile Number / Username</label><div className="input-wrap"><input type="text" value={phone} onChange={(event) => setPhone(event.target.value)} placeholder="Enter mobile number or username" required /></div><label>Password</label><div className="input-wrap password-wrap"><input type={showPassword ? 'text' : 'password'} value={password} onChange={(event) => setPassword(event.target.value)} required minLength={8} /><button type="button" className="eye-button" onClick={() => setShowPassword((value) => !value)}>◉</button></div><button className="login-button">Create account</button></form> : <form onSubmit={login}><label>Mobile Number / Username</label><div className="input-wrap"><input type="text" value={phone} onChange={(event) => setPhone(event.target.value)} placeholder="Enter mobile number or username" required /></div><label>Password</label><div className="input-wrap password-wrap"><input type={showPassword ? 'text' : 'password'} value={password} onChange={(event) => setPassword(event.target.value)} required /><button type="button" className="eye-button" onClick={() => setShowPassword((value) => !value)}>◉</button></div><label className="remember-row"><input type="checkbox" checked={remember} onChange={(event) => setRemember(event.target.checked)} /><span className="custom-check" />Remember me</label><button className="login-button" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button></form>}<p className="support-copy">{view === 'login' ? <>New to NCF? <button type="button" className="text-button" onClick={() => setView('register')}>Create an account</button></> : <>Already registered? <button type="button" className="text-button" onClick={() => setView('login')}>Sign in</button></>}</p></div></section></main>
}
