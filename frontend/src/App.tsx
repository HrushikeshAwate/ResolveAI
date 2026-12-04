import { useCallback, useEffect, useState, type ChangeEvent, type FormEvent } from 'react'
import './App.css'

const api = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'
const tokenKey = 'resolveai-token'
type Doc = { id: number; filename: string; file_type: string; file_size: number; status: string }
type Msg = { role: string; content: string; citations?: { citation: string; filename?: string }[] }
type Conversation = { id: number; title: string | null; document_ids: number[]; created_at: string; updated_at: string }
type User = { id: number; email: string; full_name: string | null; role: string }

async function call(path: string, token?: string, init: RequestInit = {}) {
  const response = await fetch(api + path, {
    ...init,
    headers: { ...(token ? { Authorization: `Bearer ${token}` } : {}), ...init.headers },
  })
  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new Error(body?.detail ?? `Request failed (${response.status})`)
  }
  if (response.status === 204) return null
  return response.json()
}

export default function App() {
  const [token, setToken] = useState('')
  const [user, setUser] = useState<User | null>(null)
  const [authReady, setAuthReady] = useState(false)
  const [authMode, setAuthMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [docs, setDocs] = useState<Doc[]>([])
  const [view, setView] = useState<'overview' | 'knowledge' | 'chat'>('overview')
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [q, setQ] = useState('')
  const [conversation, setConversation] = useState<number>()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [selectedDocIds, setSelectedDocIds] = useState<number[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const clearSession = useCallback(() => {
    localStorage.removeItem(tokenKey)
    setToken('')
    setUser(null)
    setDocs([])
    setMsgs([])
    setConversation(undefined)
    setConversations([])
    setSelectedDocIds([])
    setView('overview')
  }, [])

  const invalidateSession = useCallback((message: string) => {
    clearSession()
    setError(message)
  }, [clearSession])

  useEffect(() => {
    let active = true
    const saved = localStorage.getItem(tokenKey)
    if (!saved) {
      setAuthReady(true)
      return () => { active = false }
    }
    call('/auth/me', saved)
      .then((currentUser: User) => {
        if (active) { setToken(saved); setUser(currentUser) }
      })
      .catch(() => {
        localStorage.removeItem(tokenKey)
        if (active) setError('Your session expired. Please sign in again.')
      })
      .finally(() => { if (active) setAuthReady(true) })
    return () => { active = false }
  }, [])

  const refresh = useCallback(async (activeToken = token) => {
    if (activeToken) setDocs(await call('/documents', activeToken))
  }, [token])

  useEffect(() => {
    if (token) refresh().catch((cause: unknown) => {
      if (cause instanceof Error && cause.message.includes('401')) invalidateSession('Your session expired. Please sign in again.')
      else setError('Could not load your documents. Check that the API is running.')
    })
  }, [token, refresh, invalidateSession])

  const refreshConversations = useCallback(async (activeToken = token) => {
    if (activeToken) setConversations(await call('/conversations', activeToken))
  }, [token])

  useEffect(() => {
    if (token) refreshConversations().catch(() => setError('Could not load your chats.'))
  }, [token, refreshConversations])

  const createChat = async () => {
    if (!token) return
    setBusy(true); setError('')
    try {
      const created = await call('/conversations', token, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: 'New chat', document_ids: selectedDocIds }),
      }) as Conversation
      setConversations(current => [created, ...current])
      setConversation(created.id)
      setSelectedDocIds(created.document_ids)
      setMsgs([])
      setView('chat')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not create a chat')
    } finally { setBusy(false) }
  }

  const openChat = async (chat: Conversation) => {
    if (!token) return
    setBusy(true); setError('')
    try {
      const history = await call(`/conversations/${chat.id}/messages`, token) as Msg[]
      setConversation(chat.id)
      setSelectedDocIds(chat.document_ids ?? [])
      setMsgs(history)
      setView('chat')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not load this chat')
    } finally { setBusy(false) }
  }

  const updateChatDocuments = async (nextIds: number[]) => {
    if (!token || !conversation) { setSelectedDocIds(nextIds); return }
    setSelectedDocIds(nextIds)
    try {
      const updated = await call(`/conversations/${conversation}/documents`, token, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ document_ids: nextIds }),
      }) as Conversation
      setConversations(current => current.map(chat => chat.id === updated.id ? updated : chat))
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Could not update this chat’s documents')
      const chat = conversations.find(item => item.id === conversation)
      setSelectedDocIds(chat?.document_ids ?? [])
    }
  }

  const submitAuth = async (event: FormEvent) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      if (authMode === 'register') {
        await call('/auth/register', undefined, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, password, full_name: fullName || null }),
        })
      }
      const response = await call('/auth/login', undefined, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      })
      const nextToken = response.access_token as string
      const currentUser = await call('/auth/me', nextToken) as User
      localStorage.setItem(tokenKey, nextToken)
      setToken(nextToken)
      setUser(currentUser)
      setPassword('')
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : 'Sign in failed. Please try again.')
    } finally { setBusy(false) }
  }

  const upload = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file || !token) return
    setBusy(true); setError('')
    try {
      const form = new FormData(); form.append('file', file)
      await call('/documents/upload', token, { method: 'POST', body: form })
      await new Promise(resolve => setTimeout(resolve, 500))
      await refresh(token)
      setView('knowledge')
    } catch (cause) {
      if (cause instanceof Error && cause.message.includes('401')) invalidateSession('Your session expired. Please sign in again.')
      else setError(cause instanceof Error ? cause.message : 'Upload failed')
    } finally { setBusy(false); event.target.value = '' }
  }

  const ask = async (event: FormEvent) => {
    event.preventDefault()
    if (!q.trim() || !token) return
    const question = q.trim()
    setMsgs(current => [...current, { role: 'user', content: question }])
    setQ(''); setBusy(true); setError('')
    try {
      let conversationId = conversation
      if (!conversationId) {
        const created = await call('/conversations', token, {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ title: question.slice(0, 64), document_ids: selectedDocIds }),
        }) as Conversation
        conversationId = created.id
        setConversation(conversationId)
        setConversations(current => [created, ...current])
      } else if (!conversations.find(chat => chat.id === conversationId)?.title || conversations.find(chat => chat.id === conversationId)?.title === 'New chat') {
        setConversations(current => current.map(chat => chat.id === conversationId ? { ...chat, title: question.slice(0, 64) } : chat))
      }
      const answer = await call(`/conversations/${conversationId}/messages`, token, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: question }),
      })
      setMsgs(current => [...current, answer])
      await refreshConversations(token)
    } catch (cause) {
      if (cause instanceof Error && cause.message.includes('401')) invalidateSession('Your session expired. Please sign in again.')
      else setError(cause instanceof Error ? cause.message : 'Question failed')
    } finally { setBusy(false) }
  }

  if (!authReady) return <div className="auth-shell"><section className="auth-card"><b>◈ ResolveAI</b><p>Restoring your session…</p></section></div>

  if (!token || !user) return <div className="auth-shell">
    <section className="auth-card">
      <b className="brand">◈ ResolveAI</b>
      <label>ENGINEERING KNOWLEDGE WORKSPACE</label>
      <h1>{authMode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
      <p>{authMode === 'login' ? 'Sign in to access your organization’s documents.' : 'Create an account to start a private workspace.'}</p>
      {error && <div className="error auth-error">{error}<button onClick={() => setError('')}>×</button></div>}
      <form onSubmit={submitAuth}>
        {authMode === 'register' && <label className="field">Full name<input autoComplete="name" value={fullName} onChange={event => setFullName(event.target.value)} /></label>}
        <label className="field">Email<input type="email" autoComplete="email" required value={email} onChange={event => setEmail(event.target.value)} /></label>
        <label className="field">Password<input type="password" autoComplete={authMode === 'login' ? 'current-password' : 'new-password'} minLength={8} required value={password} onChange={event => setPassword(event.target.value)} /></label>
        <button className="primary auth-submit" disabled={busy}>{busy ? 'Please wait…' : authMode === 'login' ? 'Sign in' : 'Create account'}</button>
      </form>
      <button className="auth-switch" onClick={() => { setAuthMode(authMode === 'login' ? 'register' : 'login'); setError('') }}>
        {authMode === 'login' ? 'New to ResolveAI? Create an account' : 'Already have an account? Sign in'}
      </button>
    </section>
  </div>

  return <div className="shell">
    <aside><b>◈ ResolveAI</b><small>Engineering knowledge assistant</small>
      <nav>{(['overview', 'knowledge', 'chat'] as const).map(item => <button className={view === item ? 'active' : ''} onClick={() => setView(item)} key={item}>{item === 'overview' ? 'Overview' : item === 'knowledge' ? 'Knowledge base' : 'Ask ResolveAI'}</button>)}</nav>
      <div className="chat-list"><div className="chat-list-heading"><b>Chats</b><button onClick={createChat} disabled={busy}>＋ New</button></div>{conversations.map(chat => <button className={`chat-link ${conversation === chat.id ? 'selected' : ''}`} key={chat.id} onClick={() => openChat(chat)}>{chat.title || 'Untitled chat'}</button>)}</div>
      <div className="account"><span className="avatar">{(user.full_name || user.email).slice(0, 1).toUpperCase()}</span><span className="account-details"><b>{user.full_name || user.email}</b><small>{user.email}</small></span></div>
      <button className="logout" onClick={() => { clearSession(); setError('') }}>Log out</button>
      <p className="local">● Signed in<br /><i>Your workspace is private to your organization.</i></p>
    </aside>
    <main>
      <header><div><label>RESOLVEAI WORKSPACE</label><h1>{view === 'overview' ? 'Engineering knowledge, resolved.' : view === 'knowledge' ? 'Knowledge base' : 'Ask your documents'}</h1></div><label className="primary">{busy ? 'Working…' : 'Upload document'}<input type="file" accept=".pdf,.txt,.docx,.pptx" onChange={upload} disabled={busy} /></label></header>
      {error && <div className="error">{error}<button onClick={() => setError('')}>×</button></div>}
      {view === 'overview' && <><section className="hero"><label>GROUNDED ENGINEERING RESEARCH</label><h2>Turn technical documents into answers your team can trust.</h2><p>Upload architectural notes, runbooks, PDFs, or specs. Every response shows its supporting sources.</p><button className="primary" onClick={() => setView('knowledge')}>Add knowledge →</button></section><section className="stats"><div><b>{docs.length}</b>documents</div><div><b>{docs.filter(doc => doc.status === 'indexed').length}</b>indexed</div><div><b>Source-first</b>answer mode</div></section></>}
      {view === 'knowledge' && <section><h2>Documents</h2><p>PDF, TXT, DOCX, and PPTX up to 10 MB.</p>{docs.length === 0 ? <div className="empty"><b>Your knowledge base is empty.</b><p>Upload a document to make it searchable.</p><label className="primary">Choose a document<input type="file" accept=".pdf,.txt,.docx,.pptx" onChange={upload} /></label></div> : <div className="docs">{docs.map(doc => <article key={doc.id}><b>▤</b><span><strong>{doc.filename}</strong><small>{Math.ceil(doc.file_size / 1024)} KB · {doc.file_type}</small></span><em className={doc.status}>{doc.status}</em></article>)}</div>}</section>}
      {view === 'chat' && <section className="chat"><div className="chat-documents"><b>Documents for this chat</b><small>Only selected documents can be used to answer here.</small>{docs.length === 0 ? <span>Upload documents in Knowledge base first.</span> : docs.map(doc => <label key={doc.id}><input type="checkbox" checked={selectedDocIds.includes(doc.id)} onChange={event => updateChatDocuments(event.target.checked ? [...selectedDocIds, doc.id] : selectedDocIds.filter(id => id !== doc.id))} />{doc.filename}</label>)}</div><div className="messages">{msgs.length === 0 ? <div className="empty"><b>What do you want to understand?</b><p>{selectedDocIds.length ? 'Ask a focused question about this chat’s selected documents.' : 'Select documents above, then ask a question.'}</p></div> : msgs.map((message, index) => <article className={message.role} key={index}><b>{message.role === 'user' ? 'You' : 'ResolveAI'}</b><p>{message.content}</p>{message.citations?.map((citation, citationIndex) => <em className="cite" key={citationIndex}>↗ {citation.filename ?? citation.citation}</em>)}</article>)}</div><form onSubmit={ask}><input value={q} onChange={event => setQ(event.target.value)} placeholder="Ask about selected documents…" disabled={busy} /><button className="primary" disabled={busy || !q.trim()}>Send</button></form><small>ResolveAI will say when no supporting document context is found.</small></section>}
    </main>
  </div>
}
