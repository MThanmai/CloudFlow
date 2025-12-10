import React, { useState } from 'react';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [currentView, setCurrentView] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [token, setToken] = useState('');
  const [responses, setResponses] = useState([]);
  const [copiedId, setCopiedId] = useState(null);

  // Dynamic API URL: uses .env REACT_APP_API_URL if present, else localhost
  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const handleSignup = async () => {
    if (!email || !password) return setError('Please fill all fields');
    setLoading(true); setError('');
    try {
      const res = await fetch(`${API_URL}/auth/signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (res.ok) {
        setSuccess('✅ Signup successful! Please login.');
        setTimeout(() => {
          setEmail('');
          setPassword('');
          setCurrentView('login');
          setSuccess('');
        }, 1500);
      } else setError(data.detail || 'Signup failed');
    } catch {
      setError('Connection error. Is backend running?');
    }
    setLoading(false);
  };

  const handleLogin = async () => {
    if (!email || !password) return setError('Please fill all fields');
    setLoading(true); setError('');
    try {
      const res = await fetch(`${API_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password }),
      });
      const data = await res.json();
      if (res.ok) {
        setToken(data.access_token);
        setIsLoggedIn(true);
        setCurrentView('chat');
        setSuccess('✅ Logged in successfully!');
        setTimeout(() => setSuccess(''), 1500);
      } else setError(data.detail || 'Login failed');
    } catch {
      setError('Connection error. Is backend running?');
    }
    setLoading(false);
  };

  const handleSendQuery = async () => {
    const trimmedQuery = query.trim();
    if (!trimmedQuery) return setError('Please enter a meaningful question.');
    setLoading(true); setError(''); setQuery('');
    try {
      const res = await fetch(`${API_URL}/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({ query: trimmedQuery }),
      });
      const data = await res.json();
      if (res.ok) setResponses([...responses, { query: trimmedQuery, response: data }]);
      else {
        setError(data.detail || 'Query failed');
        setQuery(trimmedQuery);
      }
    } catch {
      setError('Connection error');
      setQuery(trimmedQuery);
    }
    setLoading(false);
  };

  const handleFeedback = async (queryId, rating) => {
    try {
      await fetch(`${API_URL}/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({ query_id: queryId, rating }),
      });
      setSuccess('✅ Feedback recorded!');
      setTimeout(() => setSuccess(''), 1500);
    } catch {
      setError('Feedback error');
    }
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setToken('');
    setResponses([]);
    setEmail('');
    setPassword('');
    setCurrentView('login');
  };

  const copyToClipboard = (text, id) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  // ===== LOGIN / SIGNUP UI =====
  if (!isLoggedIn) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#F3F4F6', padding: '1rem' }}>
        <div style={{ width: '100%', maxWidth: '28rem', borderRadius: '0.5rem', background: 'white', boxShadow: '0 6px 18px rgba(0,0,0,0.08)' }}>
          <div style={{ background: 'linear-gradient(135deg, #0369a1 0%, #0284c7 100%)', color: 'white', padding: '2rem', borderTopLeftRadius: '0.5rem', borderTopRightRadius: '0.5rem' }}>
            <h1 style={{ fontSize: '1.875rem', margin: 0 }}>CloudFlow</h1>
            <p style={{ color: '#cffafe', marginTop: '0.25rem' }}>Support Copilot</p>
          </div>
          <div style={{ padding: '2rem' }}>
            <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem' }}>
              <button onClick={() => setCurrentView('login')} style={{ flex: 1, padding: '0.5rem', borderRadius: '0.25rem', background: currentView === 'login' ? '#0369a1' : '#f0f9ff', color: currentView === 'login' ? 'white' : '#0369a1', fontWeight: 600, border: 'none', cursor: 'pointer' }}>Login</button>
              <button onClick={() => setCurrentView('signup')} style={{ flex: 1, padding: '0.5rem', borderRadius: '0.25rem', background: currentView === 'signup' ? '#0369a1' : '#f0f9ff', color: currentView === 'signup' ? 'white' : '#0369a1', fontWeight: 600, border: 'none', cursor: 'pointer' }}>Signup</button>
            </div>
            {error && <div style={{ background: '#fee2e2', color: '#b91c1c', padding: '0.75rem', borderRadius: '0.25rem', marginBottom: '1rem' }}>{error}</div>}
            {success && <div style={{ background: '#d1fae5', color: '#065f46', padding: '0.75rem', borderRadius: '0.25rem', marginBottom: '1rem' }}>{success}</div>}
            <div style={{ marginBottom: '1rem' }}>
              <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} style={{ width: '100%', border: '1px solid #bae6fd', borderRadius: '0.25rem', padding: '0.5rem 1rem', marginBottom: '1rem', outline: 'none', fontSize: '1rem' }} />
              <input type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} style={{ width: '100%', border: '1px solid #bae6fd', borderRadius: '0.25rem', padding: '0.5rem 1rem', outline: 'none', fontSize: '1rem' }} />
            </div>
            <button onClick={currentView === 'login' ? handleLogin : handleSignup} disabled={loading} style={{ width: '100%', background: loading ? '#93c5fd' : '#0369a1', color: 'white', padding: '0.5rem', borderRadius: '0.25rem', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer', border: 'none', fontSize: '1rem' }}>
              {loading ? 'Loading...' : currentView === 'login' ? 'Login' : 'Signup'}
            </button>
          </div>
        </div>
      </div>
    );
  }

  // ===== Chat / Query UI =====
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', background: '#f0f9ff' }}>
      <div style={{ background: 'linear-gradient(135deg, #0369a1 0%, #0284c7 100%)', padding: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1 style={{ color: '#cffafe', margin: 0 }}>CloudFlow</h1>
        <button onClick={handleLogout} style={{ background: '#f59e0b', color: 'white', padding: '0.5rem 1rem', borderRadius: '0.25rem', border: 'none', cursor: 'pointer', fontWeight: 600 }}>Logout</button>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', padding: '1rem', display: 'flex', flexDirection: 'column', gap: '1rem', maxWidth: '56rem', margin: '0 auto' }}>
        {responses.length === 0 && !loading && <div style={{ textAlign: 'center', marginTop: '3rem', color: '#0369a1' }}>Ask any question about our services</div>}

        {responses.map((item, idx) => {
          const answers = item.response.retrieved_faqs || [];
          const bestMatchId = item.response.best_match?.id;

          return (
            <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <div style={{ background: '#cffafe', color: '#0369a1', padding: '1rem', borderRadius: '0.5rem', maxWidth: '20rem', borderLeft: '4px solid #0369a1' }}>{item.query}</div>
              </div>

              {answers.map((ans, i) => (
                <div key={i} style={{ display: 'flex', justifyContent: 'flex-start' }}>
                  <div style={{
                    background: bestMatchId === ans.id ? 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)' : 'white',
                    border: bestMatchId === ans.id ? '1px solid #bae6fd' : '1px solid #D1D5DB',
                    padding: '1rem',
                    borderRadius: '0.5rem',
                    maxWidth: '24rem',
                    boxShadow: bestMatchId === ans.id ? '0 2px 10px rgba(0,0,0,0.08)' : 'none'
                  }}>
                    {bestMatchId === ans.id && <div style={{ color: '#10b981', fontWeight: 600, marginBottom: '0.25rem' }}>✅ Best Match</div>}
                    <p style={{ margin: 0, marginBottom: '0.5rem', color: '#0369a1' }}>{ans.answer}</p>

                    <div style={{ background: '#e0f2fe', padding: '0.5rem', borderRadius: '0.25rem', fontSize: '0.875rem', marginBottom: '0.5rem' }}>
                      <div>Confidence: {ans.confidence || 'N/A'}</div>
                      <div>Similarity: {ans.similarity_score?.toFixed(4) || 'N/A'}</div>
                      <div>Sources: {ans.sources?.join(', ') || 'N/A'}</div>
                    </div>

                    <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                      <button onClick={() => handleFeedback(ans.id, 'helpful')} style={{ background: '#10b981', color: 'white', padding: '0.25rem 0.75rem', borderRadius: '0.25rem', fontSize: '0.875rem', border: 'none', cursor: 'pointer' }}>👍 Helpful</button>
                      <button onClick={() => handleFeedback(ans.id, 'not_helpful')} style={{ background: '#ef4444', color: 'white', padding: '0.25rem 0.75rem', borderRadius: '0.25rem', fontSize: '0.875rem', border: 'none', cursor: 'pointer' }}>👎 Not Helpful</button>
                      <button onClick={() => copyToClipboard(ans.answer, i)} style={{ background: '#0369a1', color: 'white', padding: '0.25rem 0.75rem', borderRadius: '0.25rem', fontSize: '0.875rem', border: 'none', cursor: 'pointer' }}>{copiedId === i ? '✓ Copied' : '📋 Copy'}</button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          );
        })}

        {loading && <div style={{ color: '#0369a1', textAlign: 'center' }}>Loading...</div>}
      </div>

      <div style={{ padding: '1rem', background: 'white', borderTop: '1px solid #bae6fd' }}>
        <div style={{ display: 'flex', maxWidth: '56rem', margin: '0 auto', gap: '0.5rem' }}>
          <input type="text" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Ask a question..." disabled={loading} style={{ flex: 1, padding: '0.5rem 1rem', borderRadius: '0.25rem', border: '1px solid #bae6fd', outline: 'none', fontSize: '1rem' }} />
          <button onClick={handleSendQuery} disabled={loading} style={{ background: '#0369a1', color: 'white', padding: '0.5rem 1rem', borderRadius: '0.25rem', border: 'none', cursor: loading ? 'not-allowed' : 'pointer', fontWeight: 600 }}>Send</button>
        </div>
      </div>
    </div>
  );
}


