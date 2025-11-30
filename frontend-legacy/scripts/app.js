/**
 * Aethera Assist - Cozy Edition
 */

const API_BASE_URL = 'http://localhost:8000';
let currentAgent = 'motivation';
let tasks = [];

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Aethera Assist Initializing...');
    initializeApp();
    setupEventListeners();
});

async function initializeApp() {
    await loadTasks();
    renderCalendar();
    updateStreak();
    checkServerStatus();
}

async function checkServerStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/`);
        if (response.ok) {
            showToast('Connected to Aethera Backend 🌿', 'success');
        }
    } catch (e) {
        showToast('Cannot connect to backend server ⚠️', 'error');
        console.error('Server check failed:', e);
    }
}

let currentDate = new Date();

function setupEventListeners() {
    // Sidebar Navigation
    document.querySelectorAll('.nav-item[data-view]').forEach(item => {
        item.addEventListener('click', () => {
            // Update active state
            document.querySelectorAll('.nav-item[data-view]').forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');

            // Switch view
            const view = item.dataset.view;
            switchView(view);
        });
    });

    // Calendar Controls
    const prevBtn = document.getElementById('cal-prev-btn');
    const nextBtn = document.getElementById('cal-next-btn');
    const todayBtn = document.getElementById('cal-today-btn');

    if (prevBtn) prevBtn.addEventListener('click', () => changeMonth(-1));
    if (nextBtn) nextBtn.addEventListener('click', () => changeMonth(1));
    if (todayBtn) todayBtn.addEventListener('click', () => {
        currentDate = new Date();
        renderCalendar();
    });

    // Chat Form
    const chatForm = document.getElementById('chatForm');
    if (chatForm) {
        chatForm.addEventListener('submit', handleChat);
    }

    // Agent Tabs
    document.querySelectorAll('.agent-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.agent-tab').forEach(t => t.classList.remove('active'));
            tab.classList.add('active');
            currentAgent = tab.dataset.agent;

            // Add system message
            addChatMessage(`Switched to ${tab.textContent}. How can I help?`, 'agent');
        });
    });

    // FAB
    const fab = document.getElementById('addTaskBtn');
    if (fab) {
        fab.addEventListener('click', () => {
            // For now, just focus chat and ask collector
            const collectorTab = document.querySelector('[data-agent="collector"]');
            if (collectorTab) collectorTab.click();

            const input = document.getElementById('chatInput');
            if (input) {
                input.focus();
                input.value = "Add a task: ";
            }
        });
    }
}

function switchView(viewName) {
    const calendarWrapper = document.querySelector('.calendar-wrapper');
    if (!calendarWrapper) return;

    // Clear current content
    calendarWrapper.innerHTML = '';

    switch (viewName) {
        case 'calendar':
            // Re-render calendar structure
            calendarWrapper.innerHTML = `
                <div class="section-header">
                    <h2 class="section-title" id="calendarTitle"></h2>
                    <div style="display: flex; gap: 1rem;">
                        <button class="nav-item" id="cal-today-btn" style="padding: 0.5rem 1rem;">Today</button>
                        <div style="display: flex; gap: 0.5rem;">
                            <button class="nav-item" id="cal-prev-btn" style="padding: 0.5rem;">←</button>
                            <button class="nav-item" id="cal-next-btn" style="padding: 0.5rem;">→</button>
                        </div>
                    </div>
                </div>
                <div class="calendar-grid-header" style="display: grid; grid-template-columns: repeat(7, 1fr); text-align: center; margin-bottom: 1rem; font-weight: 700; color: var(--color-text-tertiary);">
                    <div>SUN</div><div>MON</div><div>TUE</div><div>WED</div><div>THU</div><div>FRI</div><div>SAT</div>
                </div>
                <div class="calendar-grid" id="calendarGrid"></div>
            `;
            // Re-attach listeners since we wiped the DOM
            setupCalendarListeners();
            renderCalendar();
            break;
        case 'tasks':
            renderTasksView(calendarWrapper);
            break;
        case 'insights':
            renderInsightsView(calendarWrapper);
            break;
        case 'settings':
            renderSettingsView(calendarWrapper);
            break;
    }
}

function setupCalendarListeners() {
    const prevBtn = document.getElementById('cal-prev-btn');
    const nextBtn = document.getElementById('cal-next-btn');
    const todayBtn = document.getElementById('cal-today-btn');

    if (prevBtn) prevBtn.addEventListener('click', () => changeMonth(-1));
    if (nextBtn) nextBtn.addEventListener('click', () => changeMonth(1));
    if (todayBtn) todayBtn.addEventListener('click', () => {
        currentDate = new Date();
        renderCalendar();
    });
}

function changeMonth(delta) {
    currentDate.setMonth(currentDate.getMonth() + delta);
    renderCalendar();
}

function renderTasksView(container) {
    container.innerHTML = `
        <div class="section-header"><h2 class="section-title">All Tasks</h2></div>
        <div style="display: flex; flex-direction: column; gap: 1rem;">
            ${tasks.map(t => `
                <div class="card" style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-weight: 600;">${t.title}</div>
                        <div style="font-size: 0.9rem; color: var(--color-text-tertiary);">Due: ${t.due_date || 'No date'}</div>
                    </div>
                    <div class="priority-${t.priority || 3}" style="padding: 0.25rem 0.5rem; border-radius: 4px; font-size: 0.8rem;">
                        ${t.priority === 1 ? 'High' : t.priority === 2 ? 'Medium' : 'Low'}
                    </div>
                </div>
            `).join('')}
            ${tasks.length === 0 ? '<div style="text-align: center; opacity: 0.7;">No tasks found.</div>' : ''}
        </div>
    `;
}

function renderInsightsView(container) {
    container.innerHTML = `
        <div class="section-header"><h2 class="section-title">Insights</h2></div>
        <div class="card">
            <h3>Productivity Stats</h3>
            <p>Tasks Completed: ${tasks.filter(t => t.completed).length}</p>
            <p>Pending Tasks: ${tasks.filter(t => !t.completed).length}</p>
        </div>
    `;
}

function renderSettingsView(container) {
    container.innerHTML = `
        <div class="section-header"><h2 class="section-title">Settings</h2></div>
        
        <div class="card" style="margin-bottom: 1rem;">
            <h3 style="margin-bottom: 1rem;">🏪 MCP Marketplace</h3>
            <button class="nav-item" onclick="alert('MCP Marketplace coming soon!')" style="padding: 0.75rem 1.5rem; width: 100%;">
                Browse Integrations & Plugins
            </button>
        </div>
        
        <div class="card" style="margin-bottom: 1rem;">
            <h3 style="margin-bottom: 1rem;">📅 Calendar Integrations</h3>
            <div style="display: flex; flex-direction: column; gap: 0.75rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">Google Calendar</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Connect</span>
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">Outlook Calendar</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Connect</span>
                </label>
            </div>
        </div>
        
        <div class="card" style="margin-bottom: 1rem;">
            <h3 style="margin-bottom: 1rem;">📧 Email Integrations</h3>
            <div style="display: flex; flex-direction: column; gap: 0.75rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">Gmail</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Connect</span>
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">Outlook.com</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Connect</span>
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">SMTP Server</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Configure</span>
                </label>
            </div>
        </div>
        
        <div class="card" style="margin-bottom: 1rem;">
            <h3 style="margin-bottom: 1rem;">💬 Messaging</h3>
            <div style="display: flex; flex-direction: column; gap: 0.75rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem; padding: 0.5rem; border-radius: 8px; background: var(--color-bg-secondary);">
                    <input type="checkbox"> 
                    <span style="flex: 1;">Telegram</span>
                    <span style="font-size: 0.8rem; opacity: 0.7;">Connect Bot</span>
                </label>
            </div>
        </div>
        
        <div class="card">
            <h3 style="margin-bottom: 1rem;">⚙️ General Preferences</h3>
            <div style="display: flex; flex-direction: column; gap: 0.75rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" checked> Enable Notifications
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" checked> Sound Effects
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem;">
                    <input type="checkbox" checked> Dark Mode
                </label>
            </div>
        </div>
    `;
}

function renderCalendar() {
    console.log('Rendering calendar...');
    const grid = document.getElementById('calendarGrid');
    const title = document.getElementById('calendarTitle');

    if (!grid || !title) return;

    grid.innerHTML = '';

    const year = currentDate.getFullYear();
    const month = currentDate.getMonth();

    const monthNames = ["January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ];

    title.textContent = `${monthNames[month]} ${year}`;

    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);

    const startDay = firstDay.getDay(); // 0-6
    const totalDays = lastDay.getDate();

    // Empty cells for previous month
    for (let i = 0; i < startDay; i++) {
        const cell = document.createElement('div');
        cell.className = 'calendar-day';
        cell.style.opacity = '0.3';
        grid.appendChild(cell);
    }

    // Days of month
    for (let day = 1; day <= totalDays; day++) {
        const cell = document.createElement('div');
        cell.className = 'calendar-day';

        const today = new Date();
        const isToday = day === today.getDate() && month === today.getMonth() && year === today.getFullYear();

        cell.innerHTML = `
            <div class="day-number ${isToday ? 'today' : ''}">${day}</div>
            <div class="day-events" id="day-${day}"></div>
        `;

        // Find tasks for this day
        const dayTasks = tasks.filter(t => {
            if (!t.due_date) return false;
            try {
                const d = new Date(t.due_date);
                return d.getDate() === day && d.getMonth() === month && d.getFullYear() === year;
            } catch (e) {
                return false;
            }
        });

        const eventsContainer = cell.querySelector('.day-events');
        dayTasks.forEach(task => {
            const event = document.createElement('div');
            event.className = `cal-event priority-${task.priority || 3}`;
            event.textContent = task.title;
            event.title = task.title;
            eventsContainer.appendChild(event);
        });

        // Add click handler to show day details
        cell.addEventListener('click', () => showDayPopup(day, month, year, dayTasks));

        grid.appendChild(cell);
    }
}

function showDayPopup(day, month, year, dayTasks) {
    const monthNames = ["January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ];

    const dateStr = `${monthNames[month]} ${day}, ${year}`;

    // Create popup overlay
    const overlay = document.createElement('div');
    overlay.style.cssText = 'position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.5); z-index: 9999; display: flex; align-items: center; justify-content: center;';

    const popup = document.createElement('div');
    popup.style.cssText = 'background: var(--color-bg-card); border-radius: 16px; padding: 2rem; max-width: 500px; width: 90%; max-height: 80vh; overflow-y: auto; box-shadow: var(--shadow-lg);';

    const tasksHtml = dayTasks.length > 0
        ? dayTasks.map(t => `
            <div style="padding: 1rem; background: var(--color-bg-secondary); border-radius: 8px; margin-bottom: 0.75rem;">
                <div style="font-weight: 600; margin-bottom: 0.25rem;">${t.title}</div>
                ${t.description ? `<div style="font-size: 0.9rem; color: var(--color-text-secondary); margin-bottom: 0.5rem;">${t.description}</div>` : ''}
                <div style="display: flex; gap: 1rem; font-size: 0.85rem; color: var(--color-text-tertiary);">
                    ${t.estimated_time ? `<span>⏱️ ${t.estimated_time}m</span>` : ''}
                    <span class="priority-${t.priority || 3}" style="padding: 0.25rem 0.5rem; border-radius: 4px;">
                        ${t.priority === 1 ? 'High' : t.priority === 2 ? 'Medium' : 'Low'}
                    </span>
                </div>
            </div>
        `).join('')
        : '<div style="text-align: center; padding: 2rem; color: var(--color-text-tertiary);">No tasks scheduled for this day 🌿</div>';

    popup.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
            <h2 style="font-family: var(--font-display); font-size: 1.5rem; margin: 0;">${dateStr}</h2>
            <button id="closePopup" style="background: none; border: none; font-size: 1.5rem; cursor: pointer; color: var(--color-text-tertiary);">×</button>
        </div>
        <div style="margin-bottom: 1rem;">
            <div style="font-weight: 600; margin-bottom: 0.5rem;">${dayTasks.length} Task${dayTasks.length !== 1 ? 's' : ''}</div>
        </div>
        ${tasksHtml}
    `;

    overlay.appendChild(popup);
    document.body.appendChild(overlay);

    // Close handlers
    const closeBtn = popup.querySelector('#closePopup');
    closeBtn.addEventListener('click', () => overlay.remove());
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) overlay.remove();
    });
}

function renderTodaysTasks() {
    const list = document.getElementById('todaysTasksList');
    if (!list) return;

    const today = new Date();

    const todaysTasks = tasks.filter(t => {
        if (!t.due_date) return false;
        try {
            const d = new Date(t.due_date);
            return d.getDate() === today.getDate() && d.getMonth() === today.getMonth() && d.getFullYear() === today.getFullYear();
        } catch (e) {
            return false;
        }
    });

    if (todaysTasks.length === 0) {
        list.innerHTML = `<div style="text-align: center; color: var(--color-text-tertiary); padding: 1rem;">No tasks due today! 🌿</div>`;
        return;
    }

    list.innerHTML = todaysTasks.map(t => `
        <div style="display: flex; align-items: center; gap: 0.75rem; padding: 0.75rem; background: var(--color-bg-secondary); border-radius: var(--radius-sm);">
            <div style="width: 12px; height: 12px; border-radius: 50%; background: var(--color-accent-sage);"></div>
            <div style="flex: 1; font-weight: 600; font-size: 0.9rem;">${t.title}</div>
            <div style="font-size: 0.8rem; color: var(--color-text-tertiary);">${t.estimated_time || 30}m</div>
        </div>
    `).join('');
}

async function handleChat(e) {
    e.preventDefault();
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    if (!message) return;

    addChatMessage(message, 'user');
    input.value = '';

    // Show typing indicator
    const typingId = addTypingIndicator();

    try {
        const response = await fetch(`${API_BASE_URL}/api/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, agent: currentAgent })
        });

        removeTypingIndicator(typingId);

        if (!response.ok) throw new Error('Network response was not ok');

        const data = await response.json();
        addChatMessage(data.response, 'agent');

        // Reload tasks if talking to collector
        if (currentAgent === 'collector') {
            await loadTasks();
        }
    } catch (error) {
        removeTypingIndicator(typingId);
        console.error('Chat error:', error);
        addChatMessage("Sorry, I'm having trouble connecting. 😔", 'agent');
        showToast('Chat connection failed', 'error');
    }
}

function addChatMessage(text, type) {
    const container = document.getElementById('chatMessages');
    if (!container) return;

    const msg = document.createElement('div');
    msg.className = `message ${type}`;

    const emojis = {
        'motivation': '💪',
        'planner': '📊',
        'collector': '📥',
        'user': '👤'
    };

    const avatar = type === 'agent' ? emojis[currentAgent] : emojis['user'];

    msg.innerHTML = `
        <div class="message-avatar">${avatar}</div>
        <div class="message-bubble">${formatMessage(text)}</div>
    `;

    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
}

function addTypingIndicator() {
    const container = document.getElementById('chatMessages');
    if (!container) return null;

    const id = 'typing-' + Date.now();
    const msg = document.createElement('div');
    msg.id = id;
    msg.className = 'message agent';
    msg.innerHTML = `
        <div class="message-avatar">...</div>
        <div class="message-bubble" style="font-style: italic; opacity: 0.7;">Thinking...</div>
    `;
    container.appendChild(msg);
    container.scrollTop = container.scrollHeight;
    return id;
}

function removeTypingIndicator(id) {
    if (!id) return;
    const el = document.getElementById(id);
    if (el) el.remove();
}

function formatMessage(text) {
    if (!text) return '';
    // Convert newlines to <br>
    return text.replace(/\n/g, '<br>');
}

async function updateStreak() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/insights`);
        if (response.ok) {
            const data = await response.json();
            const el = document.getElementById('streakValue');
            if (el) el.textContent = data.insights.streak || 0;
        }
    } catch (e) {
        console.log("Could not load streak");
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.style.padding = '1rem';
    toast.style.background = 'var(--color-bg-card)';
    toast.style.borderLeft = `4px solid ${type === 'error' ? 'var(--color-accent-rose)' : 'var(--color-accent-sage)'}`;
    toast.style.boxShadow = 'var(--shadow-lg)';
    toast.style.borderRadius = 'var(--radius-sm)';
    toast.style.animation = 'slideInRight 0.3s ease-out';
    toast.style.marginBottom = '1rem';
    toast.style.minWidth = '250px';
    toast.style.display = 'flex';
    toast.style.alignItems = 'center';
    toast.style.gap = '0.5rem';

    const icon = type === 'error' ? '⚠️' : '✅';
    toast.innerHTML = `<span>${icon}</span><span>${message}</span>`;

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
