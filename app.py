from flask import Flask, render_template_string, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'chave-super-secreta-openai-2026')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ia_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- MODELOS DO BANCO DE DADOS ---
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    conversas = db.relationship('Conversa', backref='dono', lazy=True, cascade="all, delete-orphan")

class Conversa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False, default='Nova conversa')
    mensagens = db.Column(db.Text, nullable=False, default='[]')
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=True)

with app.app_context():
    db.create_all()

# --- HTML, CSS E JS MODERNOS ---
HTML_PAGE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>OpenAI — Assistente Inteligente</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0f1117;
    --bg-gradient: radial-gradient(circle at top right, #1e2235, #0f1117 60%);
    --sidebar: rgba(18, 21, 30, 0.92);
    --surface: rgba(255, 255, 255, 0.05);
    --surface-hover: rgba(255, 255, 255, 0.1);
    --border: rgba(255, 255, 255, 0.09);
    --text: #f3f4f6;
    --text-muted: #9ca3af;
    --accent: #10b981;
    --accent-glow: rgba(16, 185, 129, 0.35);
    --user-bubble: linear-gradient(135deg, #10b981, #059669);
    --user-text: #ffffff;
    --ai-bubble: rgba(255, 255, 255, 0.06);
    --danger: #ef4444;
    --danger-bg: rgba(239, 68, 68, 0.12);
  }

  [data-theme="azul"] {
    --bg: #061224;
    --bg-gradient: radial-gradient(circle at top right, #0d2b5c, #061224 65%);
    --sidebar: rgba(7, 22, 44, 0.94);
    --accent: #38bdf8;
    --accent-glow: rgba(56, 189, 248, 0.35);
    --user-bubble: linear-gradient(135deg, #0ea5e9, #2563eb);
    --ai-bubble: rgba(56, 189, 248, 0.08);
    --border: rgba(56, 189, 248, 0.16);
  }

  [data-theme="neon"] {
    --bg: #07040e;
    --bg-gradient: radial-gradient(circle at 80% 10%, #2a0845, #07040e 60%);
    --sidebar: rgba(12, 6, 24, 0.94);
    --accent: #e879f9;
    --accent-glow: rgba(232, 121, 249, 0.45);
    --user-bubble: linear-gradient(135deg, #c026d3, #7c3aed);
    --ai-bubble: rgba(232, 121, 249, 0.07);
    --border: rgba(232, 121, 249, 0.22);
  }

  [data-theme="natalino"] {
    --bg: #180608;
    --bg-gradient: radial-gradient(circle at top right, #3d0f14, #180608 65%);
    --sidebar: rgba(28, 7, 10, 0.95);
    --accent: #22c55e;
    --accent-glow: rgba(34, 197, 94, 0.35);
    --user-bubble: linear-gradient(135deg, #dc2626, #991b1b);
    --ai-bubble: rgba(255, 255, 255, 0.06);
    --border: rgba(251, 191, 36, 0.2);
  }

  [data-theme="claro"] {
    --bg: #f8fafc;
    --bg-gradient: linear-gradient(180deg, #f1f5f9 0%, #f8fafc 100%);
    --sidebar: rgba(255, 255, 255, 0.96);
    --surface: rgba(15, 23, 42, 0.04);
    --surface-hover: rgba(15, 23, 42, 0.08);
    --border: rgba(15, 23, 42, 0.09);
    --text: #0f172a;
    --text-muted: #64748b;
    --accent: #059669;
    --accent-glow: rgba(5, 150, 105, 0.2);
    --user-bubble: linear-gradient(135deg, #10b981, #059669);
    --user-text: #ffffff;
    --ai-bubble: #ffffff;
    --danger: #dc2626;
    --danger-bg: rgba(220, 38, 38, 0.08);
  }

  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }

  body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    background-image: var(--bg-gradient);
    color: var(--text);
    height: 100dvh;
    overflow: hidden;
    display: flex;
    transition: background 0.35s ease, color 0.35s ease;
  }

  /* --- TELA DE CARREGAMENTO --- */
  #loader {
    position: fixed; inset: 0; z-index: 9999;
    background: #0b0d14;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center; gap: 18px;
    transition: opacity 0.45s ease, visibility 0.45s ease;
  }
  #loader.hide { opacity: 0; visibility: hidden; pointer-events: none; }
  .loader-ring {
    width: 52px; height: 52px; border-radius: 50%;
    border: 3px solid rgba(16, 185, 129, 0.18);
    border-top-color: #10b981;
    animation: spin 0.85s linear infinite;
  }
  .loader-title {
    font-size: 22px; font-weight: 700; letter-spacing: -0.5px;
    background: linear-gradient(90deg, #10b981, #38bdf8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  /* --- SIDEBAR --- */
  .sidebar {
    width: 280px;
    height: 100%;
    background: var(--sidebar);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    padding: 18px 14px;
    gap: 12px;
    z-index: 50;
    transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1);
  }

  .brand-row {
    display: flex; align-items: center; justify-content: space-between;
    padding: 4px 6px 10px;
    border-bottom: 1px solid var(--border);
  }
  .brand {
    font-size: 21px; font-weight: 700; letter-spacing: -0.5px;
    color: var(--accent);
    display: flex; align-items: center; gap: 8px;
  }
  .brand-dot {
    width: 10px; height: 10px; border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 12px var(--accent-glow);
  }

  .close-sidebar {
    display: none;
    background: var(--surface); border: 1px solid var(--border);
    color: var(--text); width: 34px; height: 34px;
    border-radius: 10px; font-size: 18px; cursor: pointer;
    align-items: center; justify-content: center;
  }

  .btn {
    width: 100%;
    padding: 11px 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: inherit;
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    display: flex; align-items: center; gap: 10px;
    transition: all 0.2s ease;
  }
  .btn:hover, .btn:active { background: var(--surface-hover); transform: translateY(-1px); }

  .btn-primary {
    background: var(--accent);
    border-color: transparent;
    color: #fff;
    font-weight: 600;
    box-shadow: 0 4px 16px var(--accent-glow);
  }
  .btn-primary:hover { filter: brightness(1.08); background: var(--accent); }

  .btn-danger {
    color: var(--danger);
    background: var(--danger-bg);
    border-color: rgba(239, 68, 68, 0.22);
  }

  .theme-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 10px;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
  }
  .theme-box.hidden { display: none; }
  .theme-chip {
    padding: 8px 6px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.2s;
    text-align: center;
  }
  .theme-chip:hover, .theme-chip.active {
    background: var(--accent);
    border-color: transparent;
    color: #fff;
  }
  .theme-chip:last-child { grid-column: span 2; }

  .section-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    color: var(--text-muted);
    padding: 6px 6px 2px;
  }

  .chat-list {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding-right: 2px;
  }
  .chat-item {
    padding: 10px 12px;
    border-radius: 10px;
    background: transparent;
    border: 1px solid transparent;
    color: var(--text-muted);
    font-size: 13.5px;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    transition: all 0.2s;
  }
  .chat-item:hover, .chat-item.active {
    background: var(--surface);
    border-color: var(--border);
    color: var(--text);
  }

  /* --- ÁREA PRINCIPAL --- */
  .main {
    flex: 1;
    display: flex;
    flex-direction: column;
    height: 100%;
    position: relative;
    min-width: 0;
  }

  .topbar {
    height: 60px;
    padding: 0 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    background: rgba(0, 0, 0, 0.12);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    flex-shrink: 0;
  }
  .topbar-left { display: flex; align-items: center; gap: 12px; }
  .menu-btn {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text);
    width: 40px; height: 40px;
    border-radius: 11px;
    font-size: 20px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
  }
  .status-pill {
    display: flex; align-items: center; gap: 6px;
    font-size: 12px; font-weight: 500;
    color: var(--text-muted);
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 5px 10px;
    border-radius: 999px;
  }
  .status-pill .dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 8px var(--accent-glow);
  }

  /* --- MENSAGENS --- */
  .messages {
    flex: 1;
    overflow-y: auto;
    padding: 20px 16px 12px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    scroll-behavior: smooth;
  }

  .msg-row {
    display: flex;
    width: 100%;
    animation: fadeInUp 0.25s ease;
  }
  .msg-row.user { justify-content: flex-end; }
  .msg-row.ai { justify-content: flex-start; }

  .bubble {
    max-width: 82%;
    padding: 13px 16px;
    border-radius: 18px;
    font-size: 15px;
    line-height: 1.5;
    word-wrap: break-word;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.12);
  }
  .msg-row.user .bubble {
    background: var(--user-bubble);
    color: var(--user-text);
    border-bottom-right-radius: 5px;
  }
  .msg-row.ai .bubble {
    background: var(--ai-bubble);
    border: 1px solid var(--border);
    color: var(--text);
    border-bottom-left-radius: 5px;
    backdrop-filter: blur(8px);
  }

  @keyframes fadeInUp {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* --- INPUT FLUTUANTE --- */
  .composer-wrap {
    padding: 12px 14px 16px;
    flex-shrink: 0;
  }
  .composer {
    max-width: 820px;
    margin: 0 auto;
    background: var(--sidebar);
    border: 1px solid var(--border);
    border-radius: 24px;
    padding: 6px 8px 6px 16px;
    display: flex;
    align-items: center;
    gap: 8px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
    transition: border-color 0.2s, box-shadow 0.2s;
  }
  .composer:focus-within {
    border-color: var(--accent);
    box-shadow: 0 8px 30px var(--accent-glow);
  }
  .composer input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text);
    font-family: inherit;
    font-size: 15px;
    padding: 10px 0;
  }
  .composer input::placeholder { color: var(--text-muted); }

  .send-btn {
    width: 42px; height: 42px;
    border-radius: 50%;
    border: none;
    background: var(--accent);
    color: #fff;
    font-size: 18px;
    cursor: pointer;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 4px 14px var(--accent-glow);
    transition: transform 0.15s ease, filter 0.15s ease;
    flex-shrink: 0;
  }
  .send-btn:active { transform: scale(0.92); }
  .send-btn:hover { filter: brightness(1.1); }

  /* --- OVERLAY MOBILE --- */
  .overlay {
    display: none;
    position: fixed; inset: 0;
    background: rgba(0, 0, 0, 0.55);
    backdrop-filter: blur(4px);
    z-index: 40;
  }
  .overlay.show { display: block; }

  @media (max-width: 768px) {
    .sidebar {
      position: fixed;
      left: 0; top: 0; bottom: 0;
      transform: translateX(-100%);
      width: 82%;
      max-width: 300px;
    }
    .sidebar.open { transform: translateX(0); }
    .close-sidebar { display: flex; }
    .bubble { max-width: 88%; }
  }
</style>
</head>
<body data-theme="escuro">

<div id="loader">
  <div class="loader-ring"></div>
  <div class="loader-title">OpenAI</div>
</div>

<div class="overlay" id="overlay" onclick="toggleSidebar(false)"></div>

<aside class="sidebar" id="sidebar">
  <div class="brand-row">
    <div class="brand"><span class="brand-dot"></span> OpenAI</div>
    <button class="close-sidebar" onclick="toggleSidebar(false)" aria-label="Fechar menu">✕</button>
  </div>

  <button class="btn btn-primary" onclick="novaConversa()">
    <span>＋</span> Nova conversa
  </button>

  <button class="btn" onclick="toggleThemes()">
    <span>🎨</span> Mudar tema
  </button>
  <div class="theme-box" id="themeBox">
    <button class="theme-chip" onclick="setTheme('azul', this)">Azul marinho</button>
    <button class="theme-chip" onclick="setTheme('neon', this)">Neon</button>
    <button class="theme-chip active" onclick="setTheme('escuro', this)">Escuro</button>
    <button class="theme-chip" onclick="setTheme('natalino', this)">Natalino</button>
    <button class="theme-chip" onclick="setTheme('claro', this)">Claro</button>
  </div>

  <button class="btn" id="musicBtn" onclick="toggleMusic()">
    <span>🎵</span> <span id="musicText">Tocar música</span>
  </button>

  <button class="btn btn-danger" onclick="apagarTudo()">
    <span>🗑️</span> Apagar tudo
  </button>

  <div class="section-label">Suas conversas</div>
  <div class="chat-list" id="chatList"></div>
</aside>

<main class="main">
  <header class="topbar">
    <div class="topbar-left">
      <button class="menu-btn" onclick="toggleSidebar(true)" aria-label="Abrir menu">☰</button>
      <div class="brand" style="font-size: 18px;">OpenAI</div>
    </div>
    <div class="status-pill"><span class="dot"></span> Online</div>
  </header>

  <section class="messages" id="messages">
    <div class="msg-row ai">
      <div class="bubble">Nova conversa iniciada! Pode mandar sua pergunta. ✨</div>
    </div>
  </section>

  <div class="composer-wrap">
    <form class="composer" onsubmit="enviarMensagem(event)">
      <input type="text" id="userInput" placeholder="Pergunte qualquer coisa..." autocomplete="off" required>
      <button type="submit" class="send-btn" aria-label="Enviar">➤</button>
    </form>
  </div>
</main>

<audio id="bgMusic" loop>
  <source src="/static/natal.mp3" type="audio/mpeg">
</audio>

<script>
  window.addEventListener('load', () => {
    setTimeout(() => document.getElementById('loader').classList.add('hide'), 600);
    const savedTheme = localStorage.getItem('openai_theme') || 'escuro';
    applyTheme(savedTheme);
    renderChats();
  });

  let conversas = JSON.parse(localStorage.getItem('openai_chats') || '[]');
  let chatAtualId = null;

  function toggleSidebar(open) {
    document.getElementById('sidebar').classList.toggle('open', open);
    document.getElementById('overlay').classList.toggle('show', open);
  }

  function toggleThemes() {
    document.getElementById('themeBox').classList.toggle('hidden');
  }

  function applyTheme(theme) {
    document.body.setAttribute('data-theme', theme);
    localStorage.setItem('openai_theme', theme);
    document.querySelectorAll('.theme-chip').forEach(btn => {
      btn.classList.toggle('active', btn.textContent.toLowerCase().includes(theme === 'azul' ? 'azul' : theme));
    });
  }

  function setTheme(theme) {
    applyTheme(theme);
  }

  let playing = false;
  function toggleMusic() {
    const audio = document.getElementById('bgMusic');
    const label = document.getElementById('musicText');
    if (!playing) {
      audio.play().then(() => {
        playing = true;
        label.textContent = 'Pausar música';
      }).catch(() => {
        label.textContent = 'Adicione static/natal.mp3';
      });
    } else {
      audio.pause();
      playing = false;
      label.textContent = 'Tocar música';
    }
  }

  function novaConversa() {
    chatAtualId = Date.now();
    conversas.unshift({
      id: chatAtualId,
      titulo: 'Nova conversa',
      mensagens: [{ role: 'ai', text: 'Nova conversa iniciada! Pode mandar sua pergunta. ✨' }]
    });
    saveChats();
    renderChats();
    renderMessages();
    toggleSidebar(false);
  }

  function apagarTudo() {
    if (confirm('Tem certeza que deseja apagar todas as conversas?')) {
      conversas = [];
      chatAtualId = null;
      saveChats();
      renderChats();
      document.getElementById('messages').innerHTML = `
        <div class="msg-row ai">
          <div class="bubble">Tudo limpo! Mande uma nova mensagem para começar.</div>
        </div>`;
      toggleSidebar(false);
    }
  }

  function saveChats() {
    localStorage.setItem('openai_chats', JSON.stringify(conversas));
  }

  function renderChats() {
    const list = document.getElementById('chatList');
    list.innerHTML = '';
    conversas.forEach(c => {
      const div = document.createElement('div');
      div.className = 'chat-item' + (c.id === chatAtualId ? ' active' : '');
      div.textContent = c.titulo;
      div.onclick = () => {
        chatAtualId = c.id;
        renderChats();
        renderMessages();
        toggleSidebar(false);
      };
      list.appendChild(div);
    });
  }

  function renderMessages() {
    const box = document.getElementById('messages');
    const chat = conversas.find(c => c.id === chatAtualId);
    if (!chat) return;
    box.innerHTML = '';
    chat.mensagens.forEach(m => {
      addBubble(m.role, m.text);
    });
    box.scrollTop = box.scrollHeight;
  }

  function addBubble(role, text) {
    const box = document.getElementById('messages');
    const row = document.createElement('div');
    row.className = 'msg-row ' + role;
    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = text;
    row.appendChild(bubble);
    box.appendChild(row);
    box.scrollTop = box.scrollHeight;
  }

  async function enviarMensagem(e) {
    e.preventDefault();
    const input = document.getElementById('userInput');
    const text = input.value.trim();
    if (!text) return;
    input.value = '';

    if (!chatAtualId) {
      chatAtualId = Date.now();
      conversas.unshift({ id: chatAtualId, titulo: text.slice(0, 28), mensagens: [] });
    }
    const chat = conversas.find(c => c.id === chatAtualId);
    if (chat.titulo === 'Nova conversa') chat.titulo = text.slice(0, 28);

    chat.mensagens.push({ role: 'user', text });
    addBubble('user', text);
    saveChats();
    renderChats();

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensagem: text })
      });
      const data = await res.json();
      const reply = data.resposta || 'Não consegui responder agora.';
      chat.mensagens.push({ role: 'ai', text: reply });
      addBubble('ai', reply);
      saveChats();
    } catch {
      addBubble('ai', 'Erro de conexão com o servidor. Tente novamente.');
    }
  }
</script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_PAGE)

@app.route('/api/chat', methods=['POST'])
def chat():
    dados = request.get_json() or {}
    msg = (dados.get('mensagem') or '').strip()
    if not msg:
        return jsonify({'resposta': 'Envie uma mensagem para começarmos!'})

    resposta = f'Você disse: "{msg}". Estou online com o novo visual moderno! 🚀'
    return jsonify({'resposta': resposta})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
