import { useState, useEffect, useRef } from 'react'

const API_BASE_URL = 'http://localhost:8000';

function App() {
  // State
  const [currentView, setCurrentView] = useState('calendar');
  const [currentAgent, setCurrentAgent] = useState('motivation');
  const [tasks, setTasks] = useState([]);
  const [currentDate, setCurrentDate] = useState(new Date());
  const [chatMessages, setChatMessages] = useState([
    { text: "Hi there! I'm your Motivation Coach. Ready to crush some goals today? 🌿", type: 'agent', agent: 'motivation' }
  ]);
  const [streak, setStreak] = useState(0);
  const [toasts, setToasts] = useState([]);
  const [chatInput, setChatInput] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [dayPopup, setDayPopup] = useState(null); // { day, month, year, tasks }
  const [mcpTools, setMcpTools] = useState([]);

  const chatEndRef = useRef(null);

  // Effects
  useEffect(() => {
    initializeApp();
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [chatMessages, isTyping]);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const initializeApp = async () => {
    await loadTasks();
    updateStreak();
    checkServerStatus();
    loadMcpTools();
  };

  const loadMcpTools = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/mcp/tools`);
      if (response.ok) {
        const data = await response.json();
        setMcpTools(data.tools || []);
      }
    } catch (e) {
      console.error("Could not load MCP tools", e);
    }
  };

  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadTasks = async () => {
    setIsLoading(true);
    setError(null);
    try {
      console.log(`Fetching tasks from ${API_BASE_URL}/api/tasks...`);
      const response = await fetch(`${API_BASE_URL}/api/tasks`);
      if (response.ok) {
        const data = await response.json();
        console.log('Tasks received:', data);
        setTasks(data.tasks || []);
      } else {
        const errText = await response.text();
        console.error('Failed to fetch tasks:', response.status, errText);
        setError(`Failed to load tasks: ${response.status}`);
        showToast(`Error loading tasks: ${response.status}`, 'error');
      }
    } catch (e) {
      console.error("Could not load tasks", e);
      setError(`Network error: ${e.message}`);
      showToast('Could not connect to server', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const updateStreak = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/insights`);
      if (response.ok) {
        const data = await response.json();
        setStreak(data.insights?.streak || 0);
      }
    } catch (e) {
      console.log("Could not load streak");
    }
  };

  const checkServerStatus = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/`);
      if (response.ok) {
        showToast('Connected to Aethera Backend 🌿', 'success');
      }
    } catch (e) {
      showToast('Cannot connect to backend server ⚠️', 'error');
    }
  };

  const showToast = (message, type = 'info') => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, message, type }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 3000);
  };

  // Calendar Logic
  const getCalendarDays = () => {
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const startDay = firstDay.getDay();
    const totalDays = lastDay.getDate();

    const days = [];
    // Empty cells
    for (let i = 0; i < startDay; i++) {
      days.push({ type: 'empty', key: `empty-${i}` });
    }
    // Days
    for (let day = 1; day <= totalDays; day++) {
      const isToday = isSameDay(new Date(year, month, day), new Date());
      const dayTasks = tasks.filter(t => {
        if (!t.due_date) return false;
        try {
          const d = new Date(t.due_date);
          return d.getDate() === day && d.getMonth() === month && d.getFullYear() === year;
        } catch (e) { return false; }
      });
      days.push({ type: 'day', day, month, year, isToday, tasks: dayTasks, key: `day-${day}` });
    }
    return days;
  };

  const isSameDay = (d1, d2) => {
    return d1.getDate() === d2.getDate() &&
      d1.getMonth() === d2.getMonth() &&
      d1.getFullYear() === d2.getFullYear();
  };

  const changeMonth = (delta) => {
    const newDate = new Date(currentDate);
    newDate.setMonth(newDate.getMonth() + delta);
    setCurrentDate(newDate);
  };

  // Chat Logic
  const handleChatSubmit = async (e) => {
    e.preventDefault();
    if (!chatInput.trim()) return;

    const message = chatInput.trim();
    setChatMessages(prev => [...prev, { text: message, type: 'user', agent: 'user' }]);
    setChatInput('');
    setIsTyping(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, agent: currentAgent })
      });

      if (!response.ok) throw new Error('Network response was not ok');

      const data = await response.json();
      setChatMessages(prev => [...prev, { text: data.response, type: 'agent', agent: currentAgent }]);

      if (currentAgent === 'collector') {
        await loadTasks();
      }
    } catch (error) {
      console.error('Chat error:', error);
      setChatMessages(prev => [...prev, { text: "Sorry, I'm having trouble connecting. 😔", type: 'agent', agent: currentAgent }]);
      showToast('Chat connection failed', 'error');
    } finally {
      setIsTyping(false);
    }
  };

  // Render Helpers
  const renderView = () => {
    switch (currentView) {
      case 'calendar':
        return (
          <div className="calendar-wrapper">
            <div className="section-header">
              <h2 className="section-title">
                {currentDate.toLocaleString('default', { month: 'long', year: 'numeric' })}
              </h2>
              <div style={{ display: 'flex', gap: '1rem' }}>
                <button className="nav-item" onClick={() => setCurrentDate(new Date())} style={{ padding: '0.5rem 1rem' }}>Today</button>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button className="nav-item" onClick={() => changeMonth(-1)} style={{ padding: '0.5rem' }}>←</button>
                  <button className="nav-item" onClick={() => changeMonth(1)} style={{ padding: '0.5rem' }}>→</button>
                </div>
              </div>
            </div>

            <div className="calendar-grid-header"
              style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', textAlign: 'center', marginBottom: '1rem', fontWeight: 700, color: 'var(--color-text-tertiary)' }}>
              <div>SUN</div><div>MON</div><div>TUE</div><div>WED</div><div>THU</div><div>FRI</div><div>SAT</div>
            </div>

            <div className="calendar-grid">
              {getCalendarDays().map(cell => {
                if (cell.type === 'empty') {
                  return <div key={cell.key} className="calendar-day" style={{ opacity: 0.3 }}></div>;
                }
                return (
                  <div key={cell.key} className="calendar-day" onClick={() => setDayPopup(cell)}>
                    <div className={`day-number ${cell.isToday ? 'today' : ''}`}>{cell.day}</div>
                    <div className="day-events">
                      {cell.tasks.map((t, i) => (
                        <div key={i} className={`cal-event priority-${t.priority || 3}`} title={t.title}>
                          {t.title}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        );
      case 'tasks':
        return (
          <div className="calendar-wrapper">
            <div className="section-header"><h2 className="section-title">All Tasks</h2></div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {isLoading && <div style={{ textAlign: 'center', padding: '2rem' }}>Loading tasks...</div>}
              {error && <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-accent-rose)' }}>{error}</div>}
              {!isLoading && !error && tasks.map((t, i) => (
                <div key={i} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div>
                    <div style={{ fontWeight: 600 }}>{t.title}</div>
                    <div style={{ fontSize: '0.9rem', color: 'var(--color-text-tertiary)' }}>Due: {t.due_date ? new Date(t.due_date).toLocaleString() : 'No date'}</div>
                  </div>
                  <div className={`priority-${t.priority || 3}`} style={{ padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.8rem' }}>
                    {t.priority === 1 ? 'High' : t.priority === 2 ? 'Medium' : 'Low'}
                  </div>
                </div>
              ))}
              {!isLoading && !error && tasks.length === 0 && <div style={{ textAlign: 'center', opacity: 0.7 }}>No tasks found.</div>}
            </div>
          </div>
        );
      case 'insights':
        return (
          <div className="calendar-wrapper">
            <div className="section-header"><h2 className="section-title">Insights</h2></div>
            <div className="card">
              <h3>Productivity Stats</h3>
              <p>Tasks Completed: {tasks.filter(t => t.completed).length}</p>
              <p>Pending Tasks: {tasks.filter(t => !t.completed).length}</p>
            </div>
          </div>
        );
      case 'settings':
        return (
          <div className="calendar-wrapper">
            <div className="section-header"><h2 className="section-title">Settings</h2></div>
            <div className="card" style={{ marginBottom: '1rem' }}>
              <h3 style={{ marginBottom: '1rem' }}>🏪 MCP Marketplace</h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                {mcpTools.length > 0 ? (
                  mcpTools.map((tool, i) => (
                    <div key={i} style={{ padding: '0.75rem', background: 'var(--color-bg-secondary)', borderRadius: '8px' }}>
                      <div style={{ fontWeight: '600', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <span style={{ fontSize: '0.8rem', padding: '2px 6px', background: 'var(--color-accent-blue)', color: 'white', borderRadius: '4px' }}>{tool.server}</span>
                        {tool.name}
                      </div>
                      <div style={{ fontSize: '0.9rem', color: 'var(--color-text-secondary)', marginTop: '0.25rem' }}>{tool.description}</div>
                    </div>
                  ))
                ) : (
                  <div style={{ textAlign: 'center', padding: '1rem', color: 'var(--color-text-tertiary)' }}>
                    No tools connected. Add servers in backend/config/mcp_servers.json
                  </div>
                )}
              </div>
            </div>
            {/* ... other settings ... */}
          </div>
        );
      default:
        return null;
    }
  };

  const getTodaysTasks = () => {
    const today = new Date();
    return tasks.filter(t => {
      if (!t.due_date) return false;
      try {
        const d = new Date(t.due_date);
        return d.getDate() === today.getDate() && d.getMonth() === today.getMonth() && d.getFullYear() === today.getFullYear();
      } catch (e) { return false; }
    });
  };

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-icon">✨</div>
          <div className="logo-text">Aethera</div>
        </div>

        <nav className="nav-menu">
          {['calendar', 'tasks', 'insights', 'settings'].map(view => (
            <div key={view}
              className={`nav-item ${currentView === view ? 'active' : ''}`}
              onClick={() => setCurrentView(view)}>
              <span className="nav-icon">
                {view === 'calendar' ? '📅' : view === 'tasks' ? '✅' : view === 'insights' ? '📊' : '⚙️'}
              </span>
              <span style={{ textTransform: 'capitalize' }}>{view}</span>
            </div>
          ))}
        </nav>

        <div style={{ marginTop: 'auto' }}>
          <div className="card" style={{ background: 'var(--color-accent-rose)', color: 'white', border: 'none' }}>
            <div style={{ fontWeight: 700, marginBottom: '0.5rem' }}>Daily Streak</div>
            <div style={{ fontSize: '2rem', fontWeight: 800 }}>🔥 <span>{streak}</span></div>
            <div style={{ fontSize: '0.9rem', opacity: 0.9 }}>Keep it up!</div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="main-content">
        {renderView()}

        {/* Right Column: Chat & Tools */}
        <div className="right-panel">
          {/* Agent Chat */}
          <div className="card chat-container">
            <div className="agent-tabs">
              {['motivation', 'planner', 'collector'].map(agent => (
                <div key={agent}
                  className={`agent-tab ${currentAgent === agent ? 'active' : ''}`}
                  onClick={() => {
                    setCurrentAgent(agent);
                    setChatMessages(prev => [...prev, { text: `Switched to ${agent}. How can I help?`, type: 'agent', agent }]);
                  }}>
                  {agent.charAt(0).toUpperCase() + agent.slice(1)}
                </div>
              ))}
            </div>

            <div className="chat-messages">
              {chatMessages.map((msg, i) => (
                <div key={i} className={`message ${msg.type}`}>
                  <div className="message-avatar">
                    {msg.type === 'agent' ?
                      (msg.agent === 'motivation' ? '💪' : msg.agent === 'planner' ? '📊' : '📥')
                      : '👤'}
                  </div>
                  <div className="message-bubble" dangerouslySetInnerHTML={{ __html: msg.text.replace(/\n/g, '<br>') }}></div>
                </div>
              ))}
              {isTyping && (
                <div className="message agent">
                  <div className="message-avatar">...</div>
                  <div className="message-bubble" style={{ fontStyle: 'italic', opacity: 0.7 }}>Thinking...</div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            <form className="chat-input-area" onSubmit={handleChatSubmit}>
              <input type="text" className="chat-input" placeholder="Type a message..."
                value={chatInput} onChange={e => setChatInput(e.target.value)}
                autoComplete="off" />
              <button type="submit" className="send-btn">↑</button>
            </form>
          </div>

          {/* Quick Insights */}
          <div className="card">
            <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.2rem', marginBottom: '1rem' }}>Today's Focus</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              {getTodaysTasks().length > 0 ? getTodaysTasks().map((t, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.75rem', background: 'var(--color-bg-secondary)', borderRadius: 'var(--radius-sm)' }}>
                  <div style={{ width: '12px', height: '12px', borderRadius: '50%', background: 'var(--color-accent-sage)' }}></div>
                  <div style={{ flex: 1, fontWeight: 600, fontSize: '0.9rem' }}>{t.title}</div>
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text-tertiary)' }}>{t.estimated_time || 30}m</div>
                </div>
              )) : (
                <div style={{ textAlign: 'center', color: 'var(--color-text-tertiary)', padding: '1rem' }}>No tasks due today! 🌿</div>
              )}
            </div>
          </div>
        </div>
      </main>

      {/* Floating Action Button */}
      <div className="fab" title="Add New Task" onClick={() => {
        setCurrentAgent('collector');
        // Focus chat input
        document.querySelector('.chat-input')?.focus();
        setChatInput("Add a task: ");
      }}>+</div>

      {/* Toast Container */}
      <div style={{ position: 'fixed', top: '2rem', right: '2rem', zIndex: 1000, display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {toasts.map(t => (
          <div key={t.id} className={`toast ${t.type}`} style={{
            padding: '1rem',
            background: 'var(--color-bg-card)',
            borderLeft: `4px solid ${t.type === 'error' ? 'var(--color-accent-rose)' : 'var(--color-accent-sage)'}`,
            boxShadow: 'var(--shadow-lg)',
            borderRadius: 'var(--radius-sm)',
            animation: 'slideInRight 0.3s ease-out',
            minWidth: '250px',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <span>{t.type === 'error' ? '⚠️' : '✅'}</span><span>{t.message}</span>
          </div>
        ))}
      </div>

      {/* Day Popup */}
      {dayPopup && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', zIndex: 9999, display: 'flex', alignItems: 'center', justifyContent: 'center' }}
          onClick={(e) => e.target === e.currentTarget && setDayPopup(null)}>
          <div style={{ background: 'var(--color-bg-card)', borderRadius: '16px', padding: '2rem', maxWidth: '500px', width: '90%', maxHeight: '80vh', overflowY: 'auto', boxShadow: 'var(--shadow-lg)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
              <h2 style={{ fontFamily: 'var(--font-display)', fontSize: '1.5rem', margin: 0 }}>
                {new Date(dayPopup.year, dayPopup.month, dayPopup.day).toLocaleDateString('default', { month: 'long', day: 'numeric', year: 'numeric' })}
              </h2>
              <button onClick={() => setDayPopup(null)} style={{ background: 'none', border: 'none', fontSize: '1.5rem', cursor: 'pointer', color: 'var(--color-text-tertiary)' }}>×</button>
            </div>
            <div style={{ marginBottom: '1rem' }}>
              <div style={{ fontWeight: 600, marginBottom: '0.5rem' }}>{dayPopup.tasks.length} Task{dayPopup.tasks.length !== 1 ? 's' : ''}</div>
            </div>
            {dayPopup.tasks.length > 0 ? dayPopup.tasks.map((t, i) => (
              <div key={i} style={{ padding: '1rem', background: 'var(--color-bg-secondary)', borderRadius: '8px', marginBottom: '0.75rem' }}>
                <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>{t.title}</div>
                {t.description && <div style={{ fontSize: '0.9rem', color: 'var(--color-text-secondary)', marginBottom: '0.5rem' }}>{t.description}</div>}
                <div style={{ display: 'flex', gap: '1rem', fontSize: '0.85rem', color: 'var(--color-text-tertiary)' }}>
                  {t.estimated_time && <span>⏱️ {t.estimated_time}m</span>}
                  <span className={`priority-${t.priority || 3}`} style={{ padding: '0.25rem 0.5rem', borderRadius: '4px' }}>
                    {t.priority === 1 ? 'High' : t.priority === 2 ? 'Medium' : 'Low'}
                  </span>
                </div>
              </div>
            )) : (
              <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-text-tertiary)' }}>No tasks scheduled for this day 🌿</div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default App
