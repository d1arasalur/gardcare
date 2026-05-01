/* =====================================================
   GarCare — Main JavaScript
   ===================================================== */

'use strict';

// ── Clock ──
function updateClock() {
  const el = document.getElementById('topbarClock');
  if (!el) return;
  const now = new Date();
  const time = now.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true });
  const date = now.toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
  el.textContent = `${date} · ${time}`;
}
setInterval(updateClock, 1000);
updateClock();

// ── Modals ──
function openModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.add('open');
    document.body.style.overflow = 'hidden';
    const firstInput = el.querySelector('input:not([type=hidden]), select, textarea');
    if (firstInput) setTimeout(() => firstInput.focus(), 100);
  }
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.remove('open');
    document.body.style.overflow = '';
  }
}

// Close modal on overlay click
document.addEventListener('click', function (e) {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('open');
    document.body.style.overflow = '';
  }
});

// Close modal on Escape
document.addEventListener('keydown', function (e) {
  if (e.key === 'Escape') {
    document.querySelectorAll('.modal-overlay.open').forEach(el => {
      el.classList.remove('open');
      document.body.style.overflow = '';
    });
  }
});

// ── Sidebar Mobile Toggle ──
function toggleSidebar() {
  const sidebar = document.querySelector('.sidebar');
  if (sidebar) sidebar.classList.toggle('open');
}

// ── Auto-dismiss Alerts ──
function initAlerts() {
  document.querySelectorAll('.alert').forEach(alert => {
    // Auto dismiss after 4.5s
    setTimeout(() => dismissAlert(alert), 4500);
    // Close button
    const btn = alert.querySelector('.alert-close');
    if (btn) btn.addEventListener('click', () => dismissAlert(alert));
  });
}

function dismissAlert(alert) {
  alert.style.opacity = '0';
  alert.style.transform = 'translateX(20px)';
  alert.style.transition = 'all 0.3s';
  setTimeout(() => alert.remove(), 300);
}

// ── CSRF helper ──
function getCsrfToken() {
  const el = document.querySelector('[name=csrfmiddlewaretoken]');
  if (el) return el.value;
  const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
  return cookie ? cookie.split('=')[1].trim() : '';
}

// ── AI Chat ──
function initAiChat() {
  const form = document.getElementById('chatForm');
  const input = document.getElementById('chatInput');
  const messages = document.getElementById('chatMessages');
  if (!form || !input || !messages) return;

  // Auto-resize textarea
  input.addEventListener('input', () => {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 120) + 'px';
  });

  // Send on Enter (Shift+Enter = newline)
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  document.getElementById('chatSendBtn')?.addEventListener('click', sendMessage);

  // Hint chips
  document.querySelectorAll('.chat-hint-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      input.value = chip.textContent.trim();
      input.focus();
      sendMessage();
    });
  });

  async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;

    input.value = '';
    input.style.height = 'auto';

    appendMessage('user', text);

    // Remove hint chips after first message
    const hints = document.querySelector('.chat-hints');
    if (hints) hints.remove();

    const thinking = appendThinking();
    scrollToBottom();

    try {
      const resp = await fetch('/api/ai-chat/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({ message: text }),
      });
      const data = await resp.json();
      thinking.remove();
      appendMessage('assistant', data.response || data.error || 'Sorry, I could not process that.');
    } catch (err) {
      thinking.remove();
      appendMessage('assistant', '⚠️ Network error. Please check your connection and try again.');
    }
    scrollToBottom();
  }

  function appendMessage(role, text) {
    const now = new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', hour12: true });
    const div = document.createElement('div');
    div.className = `chat-msg ${role}`;
    const avatar = role === 'assistant' ? '🌿' : '👤';
    div.innerHTML = `
      <div class="chat-avatar">${avatar}</div>
      <div>
        <div class="chat-bubble">${formatMarkdown(text)}</div>
        <div class="chat-time">${now}</div>
      </div>`;
    messages.appendChild(div);
  }

  function appendThinking() {
    const div = document.createElement('div');
    div.className = 'chat-msg assistant';
    div.innerHTML = `
      <div class="chat-avatar">🌿</div>
      <div>
        <div class="chat-bubble">
          <div class="chat-thinking">
            <span></span><span></span><span></span>
            <small>Thinking...</small>
          </div>
        </div>
      </div>`;
    messages.appendChild(div);
    return div;
  }

  function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
  }

  // Simple markdown → HTML
  function formatMarkdown(text) {
    return text
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.+?)\*/g, '<em>$1</em>')
      .replace(/`(.+?)`/g, '<code>$1</code>')
      .replace(/^### (.+)$/gm, '<h4>$1</h4>')
      .replace(/^## (.+)$/gm, '<h3>$1</h3>')
      .replace(/^# (.+)$/gm, '<h2>$1</h2>')
      .replace(/^\* (.+)$/gm, '<li>$1</li>')
      .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
      .replace(/(<li>.*<\/li>\n?)+/g, m => `<ul>${m}</ul>`)
      .replace(/\n\n/g, '</p><p>')
      .replace(/\n/g, '<br>')
      .replace(/^(?!<)(.+)$/gm, '<p>$1</p>')
      .replace(/<p><\/p>/g, '');
  }
}

// ── Crop Progress Bars ──
function animateBars() {
  document.querySelectorAll('.crop-progress-bar[data-pct]').forEach(bar => {
    const pct = parseFloat(bar.getAttribute('data-pct')) || 0;
    setTimeout(() => { bar.style.width = pct + '%'; }, 100);
  });
}

// ── Confirm Delete ──
function confirmDelete(url, name) {
  if (confirm(`Delete "${name}"? This cannot be undone.`)) {
    const form = document.createElement('form');
    form.method = 'POST';
    form.action = url;
    form.innerHTML = `<input type="hidden" name="csrfmiddlewaretoken" value="${getCsrfToken()}">`;
    document.body.appendChild(form);
    form.submit();
  }
}

// ── Tabs ──
function initTabs() {
  document.querySelectorAll('[data-tab-trigger]').forEach(btn => {
    btn.addEventListener('click', () => {
      const group = btn.closest('[data-tab-group]');
      const target = btn.getAttribute('data-tab-trigger');
      if (!group) return;
      group.querySelectorAll('[data-tab-trigger]').forEach(b => b.classList.remove('active'));
      group.querySelectorAll('[data-tab-panel]').forEach(p => p.classList.add('hidden'));
      btn.classList.add('active');
      const panel = group.querySelector(`[data-tab-panel="${target}"]`);
      if (panel) panel.classList.remove('hidden');
    });
  });
}

// ── Number Counters ──
function animateCounters() {
  document.querySelectorAll('.stat-value[data-count]').forEach(el => {
    const target = parseInt(el.getAttribute('data-count'), 10);
    let current = 0;
    const step = Math.ceil(target / 30);
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 30);
  });
}

// ── Init ──
document.addEventListener('DOMContentLoaded', () => {
  initAlerts();
  initAiChat();
  animateBars();
  initTabs();
  animateCounters();
});
