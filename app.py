from flask import Flask, render_template_string, request, jsonify
import os
import urllib.request
import urllib.error
import json

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave-secreta-openai-2026")

AI_API_KEY = os.environ.get("AI_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
AI_API_URL = os.environ.get("AI_API_URL") or "https://api.openai.com/v1/chat/completions"
AI_MODEL = os.environ.get("AI_MODEL") or "gpt-4o-mini"

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OpenAI — Assistente de IA</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #070d12;
    --bg-grad: radial-gradient(circle at 50% 18%, rgba(20, 184, 166, 0.16), transparent 45%),
               radial-gradient(circle at 80% 85%, rgba(56, 189, 248, 0.1), transparent 45%);
    --sidebar: #091217;
    --panel: rgba(13, 24, 31, 0.88);
    --card: rgba(15, 29, 38, 0.85);
    --card-hover: rgba(24, 46, 60, 0.95);
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: rgba(148, 163, 184, 0.16);
    --accent: #14b8a6;
    --accent-soft: rgba(20, 184, 166, 0.16);
    --user-bg: #0d9488;
    --ai-bg: rgba(15, 29, 38, 0.9);
    --danger: #f87171;
    --danger-bg: rgba(248, 113, 113, 0.12);
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
  }

  body[data-theme="azul"] {
    --bg: #051024;
    --bg-grad: radial-gradient(circle at 50% 18%, rgba(56, 189, 248, 0.18), transparent 48%);
    --sidebar: #07162e;
    --panel: rgba(10, 25, 52, 0.9);
    --card: rgba(13, 32, 66, 0.88);
    --card-hover: rgba(20, 48, 96, 0.96);
    --accent: #38bdf8;
    --accent-soft: rgba(56, 189, 248, 0.16);
    --user-bg: #0284c7;
  }

  body[data-theme="neon"] {
    --bg: #080412;
    --bg-grad: radial-gradient(circle at 50% 18%, rgba(217, 70, 239, 0.2), transparent 48%);
    --sidebar: #0d061c;
    --panel: rgba(20, 10, 40, 0.9);
    --card: rgba(27, 14, 54, 0.88);
    --card-hover: rgba(40, 21, 78, 0.96);
    --accent: #e879f9;
    --accent-soft: rgba(232, 121, 249, 0.18);
    --user-bg: #a21caf;
  }

  body[data-theme="natalino"] {
    --bg: #140507;
    --bg-grad: radial-gradient(circle at 50% 18%, rgba(34, 197, 94, 0.14), transparent 45%),
               radial-gradient(circle at 80% 80%, rgba(239, 68, 68, 0.14), transparent 45%);
    --sidebar: #1a070a;
    --panel: rgba(34, 10, 14, 0.9);
    --card: rgba(44, 13, 18, 0.88);
    --card-hover: rgba(62, 19, 26, 0.96);
    --accent: #22c55e;
    --accent-soft: rgba(34, 197, 94, 0.16);
    --user-bg: #b91c1c;
    --border: rgba(250, 204, 21, 0.2);
  }

  body[data-theme="claro"] {
    --bg: #f1f5f9;
    --bg-grad: radial-gradient(circle at 50% 18%, rgba(13, 148, 136, 0.1), transparent 48%);
    --sidebar: #ffffff;
    --panel: rgba(255, 255, 255, 0.92);
    --card: #ffffff;
    --card-hover: #f8fafc;
    --text: #0f172a;
    --muted: #64748b;
    --border: rgba(15, 23, 42, 0.12);
    --accent: #0d9488;
    --accent-soft: rgba(13, 148, 136, 0.12);
    --user-bg: #0d9488;
    --ai-bg: #ffffff;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-tap-highlight-color: transparent;
  }

  html, body {
    height: 100%;
    font-family: "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg);
    background-image: var(--bg-grad);
    color: var(--text);
    overflow: hidden;
    transition: background-color 0.35s var(--ease), color 0.25s ease;
  }

  /* --- LUZES DECORATIVAS --- */
  .string-lights {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 22px;
    display: flex;
    justify-content: space-around;
    align-items: flex-start;
    pointer-events: none;
    z-index: 45;
    padding: 0 18px;
  }
  .bulb {
    width: 8px;
    height: 12px;
    border-radius: 50%;
    margin-top: 2px;
    animation: bulbGlow 2.2s ease-in-out infinite;
  }
  .bulb:nth-child(4n+1) { background: #ef4444; box-shadow: 0 2px 10px #ef4444; animation-delay: 0s; }
  .bulb:nth-child(4n+2) { background: #22c55e; box-shadow: 0 2px 10px #22c55e; animation-delay: 0.4s; }
  .bulb:nth-child(4n+3) { background: #facc15; box-shadow: 0 2px 10px #facc15; animation-delay: 0.8s; }
  .bulb:nth-child(4n+4) { background: #38bdf8; box-shadow: 0 2px 10px #38bdf8; animation-delay: 1.2s; }

  @keyframes bulbGlow {
    0%, 100% { opacity: 0.55; transform: scale(0.95); }
    50% { opacity: 1; transform: scale(1.1); }
  }

  /* --- LAYOUT --- */
  .layout {
    display: flex;
    height: 100dvh;
    width: 100%;
    position: relative;
    overflow: hidden;
  }

  .sidebar {
    width: 268px;
    flex-shrink: 0;
    background: var(--sidebar);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    padding: 20px 14px 14px;
    gap: 9px;
    z-index: 30;
    transition: transform 0.32s var(--ease);
  }

  .brand-box {
    padding: 2px 6px 10px;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  .brand-name {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .brand-sub {
    font-size: 12px;
    color: var(--muted);
    padding: 2px 6px 6px;
  }

  .close-sidebar {
    display: none;
    width: 32px;
    height: 32px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    cursor: pointer;
  }

  .nav-btn {
    width: 100%;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-family: inherit;
    font-size: 13px;
    font-weight: 500;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 9px;
    transition: transform 0.2s var(--ease), background 0.2s ease, border-color 0.2s ease;
  }
  .nav-btn:hover {
    background: var(--card-hover);
    border-color: var(--accent);
    transform: translateY(-1px);
  }
  .nav-btn:active {
    transform: scale(0.97);
  }
  .nav-btn.primary {
    background: var(--accent-soft);
    border-color: rgba(20, 184, 166, 0.35);
    color: var(--text);
    font-weight: 600;
  }
  .nav-btn.danger {
    color: var(--danger);
    background: var(--danger-bg);
    border-color: rgba(248, 113, 113, 0.2);
  }

  .theme-drawer {
    display: none;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    padding: 8px;
    border-radius: 10px;
    background: rgba(0, 0, 0, 0.2);
    border: 1px solid var(--border);
  }
  .theme-drawer.open {
    display: grid;
    animation: fadeUp 0.22s var(--ease);
  }
  .theme-pill {
    padding: 7px 8px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: all 0.18s ease;
  }
  .theme-pill.active, .theme-pill:hover {
    border-color: var(--accent);
    background: var(--accent-soft);
  }

  .chat-history {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 4px;
  }
  .history-item {
    padding: 9px 11px;
    border-radius: 9px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--muted);
    font-size: 12.5px;
    text-align: left;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .history-item.active, .history-item:hover {
    background: var(--card);
    color: var(--text);
    border-color: var(--border);
  }

  .sidebar-footer {
    padding-top: 10px;
    border-top: 1px solid var(--border);
    font-size: 11.5px;
    color: var(--muted);
    display: flex;
    align-items: center;
    gap: 7px;
  }
  .dot-live {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #22c55e;
    box-shadow: 0 0 8px #22c55e;
  }

  /* --- ÁREA PRINCIPAL --- */
  .main {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    height: 100dvh;
  }

  .mobile-bar {
    display: none;
    height: 54px;
    padding: 0 14px;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid var(--border);
    background: var(--panel);
  }
  .menu-toggle {
    width: 36px;
    height: 36px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    font-size: 18px;
    cursor: pointer;
  }

  .content {
    flex: 1;
    overflow-y: auto;
    padding: 28px 20px 18px;
    display: flex;
    flex-direction: column;
  }

  /* --- HERO INICIAL --- */
  .hero {
    max-width: 760px;
    width: 100%;
    margin: auto;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 14px;
    animation: fadeUp 0.4s var(--ease);
  }

  .orb-wrap {
    position: relative;
    width: 74px;
    height: 74px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 4px;
  }
  .orb {
    width: 62px;
    height: 62px;
    border-radius: 50%;
    background: conic-gradient(from 120deg, #14b8a6, #38bdf8, #a855f7, #f43f5e, #14b8a6);
    box-shadow: 0 0 34px var(--accent-soft);
    animation: orbSpin 7s linear infinite;
  }
  .orb-inner {
    position: absolute;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 30%, rgba(255,255,255,0.45), rgba(15,23,42,0.85));
    backdrop-filter: blur(6px);
  }
  .hat {
    position: absolute;
    top: -12px;
    right: -4px;
    font-size: 26px;
    transform: rotate(18deg);
    filter: drop-shadow(0 2px 6px rgba(0,0,0,0.4));
  }

  @keyframes orbSpin {
    to { transform: rotate(360deg); }
  }

  .hero h1 {
    font-size: clamp(26px, 4vw, 38px);
    font-weight: 700;
    letter-spacing: -0.03em;
  }
  .hero-lead {
    font-size: 14px;
    color: var(--muted);
    max-width: 500px;
    line-height: 1.55;
  }
  .hero-note {
    font-size: 12px;
    color: var(--muted);
    opacity: 0.82;
  }

  .suggestions {
    margin-top: 12px;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    text-align: left;
  }

  .sug-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    cursor: pointer;
    display: flex;
    flex-direction: column;
    gap: 6px;
    transition: transform 0.22s var(--ease), border-color 0.22s ease, background 0.22s ease;
  }
  .sug-card:hover {
    transform: translateY(-3px);
    border-color: var(--accent);
    background: var(--card-hover);
  }
  .sug-tag {
    font-size: 12px;
    font-weight: 600;
    color: var(--accent);
  }
  .sug-text {
    font-size: 12.5px;
    color: var(--muted);
    line-height: 1.45;
  }

  /* --- MENSAGENS --- */
  .msg-stream {
    display: none;
    max-width: 780px;
    width: 100%;
    margin: 0 auto;
    flex-direction: column;
    gap: 12px;
  }
  .msg-stream.active {
    display: flex;
  }

  .msg-line {
    display: flex;
    animation: fadeUp 0.26s var(--ease);
  }
  .msg-line.user { justify-content: flex-end; }
  .msg-line.ai { justify-content: flex-start; }

  .bubble {
    max-width: min(82%, 580px);
    padding: 12px 16px;
    border-radius: 16px;
    font-size: 14px;
    line-height: 1.55;
    border: 1px solid var(--border);
    overflow-wrap: anywhere;
  }
  .msg-line.user .bubble {
    background: var(--user-bg);
    color: #fff;
    border-color: transparent;
    border-bottom-right-radius: 4px;
  }
  .msg-line.ai .bubble {
    background: var(--ai-bg);
    color: var(--text);
    border-bottom-left-radius: 4px;
  }

  /* --- BARRA INFERIOR --- */
  .composer-wrap {
    padding: 10px 20px 14px;
    flex-shrink: 0;
  }
  .composer-box {
    max-width: 780px;
    margin: 0 auto;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 7px 8px 7px 14px;
    display: flex;
    align-items: center;
    gap: 10px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.25);
    transition: border-color 0.2s ease;
  }
  .composer-box:focus-within {
    border-color: var(--accent);
  }
  .composer-box input {
    flex: 1;
    min-width: 0;
    border: none;
    outline: none;
    background: transparent;
    color: var(--text);
    font-family: inherit;
    font-size: 14px;
  }
  .composer-box input::placeholder {
    color: var(--muted);
  }

  .send-circle {
    width: 38px;
    height: 38px;
    border-radius: 50%;
    border: none;
    background: var(--accent);
    color: #051316;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.18s var(--ease);
  }
  .send-circle:hover {
    transform: scale(1.06);
  }
  .send-circle:active {
    transform: scale(0.92);
  }

  .composer-hint {
    max-width: 780px;
    margin: 7px auto 0;
    text-align: center;
    font-size: 11px;
    color: var(--muted);
    opacity: 0.75;
  }

  .backdrop {
    display: none;
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    z-index: 20;
  }
  .backdrop.open { display: block; }

  @keyframes fadeUp {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
  }

  @media (max-width: 820px) {
    .mobile-bar { display: flex; }
    .close-sidebar { display: inline-flex; align-items: center; justify-content: center; }
    .sidebar {
      position: fixed;
      top: 0;
      bottom: 0;
      left: 0;
      transform: translateX(-100%);
    }
    .sidebar.open { transform: translateX(0); }
    .suggestions { grid-template-columns: 1fr; }
  }
</style>
</head>
<body data-theme="escuro">

<div class="string-lights" aria-hidden="true">
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
</div>

<div class="layout">
  <div class="backdrop" id="backdrop" onclick="toggleSidebar(false)"></div>

  <aside class="sidebar" id="sidebar">
    <div class="brand-box">
      <div class="brand-name">OpenAI <span>👑</span></div>
      <button class="close-sidebar" type="button" onclick="toggleSidebar(false)">✕</button>
    </div>
    <div class="brand-sub">assistente de IA</div>

    <button class="nav-btn primary" type="button" onclick="newChat()">+ Nova conversa</button>
    <button class="nav-btn" type="button" onclick="toggleThemeDrawer()">🎨 Aparência</button>

    <div class="theme-drawer" id="themeDrawer">
      <button class="theme-pill" type="button" data-theme="azul" onclick="setTheme('azul')">Azul</button>
      <button class="theme-pill" type="button" data-theme="neon" onclick="setTheme('neon')">Neon</button>
      <button class="theme-pill active" type="button" data-theme="escuro" onclick="setTheme('escuro')">Escuro</button>
      <button class="theme-pill" type="button" data-theme="natalino" onclick="setTheme('natalino')">Natalino</button>
      <button class="theme-pill" type="button" data-theme="claro" onclick="setTheme('claro')">Claro</button>
    </div>

    <button class="nav-btn" type="button" onclick="toggleMusic()">
      <span id="musicStatus">🎵 Música: desligada</span>
    </button>

    <button class="nav-btn danger" type="button" onclick="clearAll()">🗑️ Apagar tudo</button>

    <div class="chat-history" id="chatHistory"></div>

    <div class="sidebar-footer">
      <span class="dot-live"></span>
      <span>Online • {{ model_name }}</span>
    </div>
  </aside>

  <main class="main">
    <header class="mobile-bar">
      <button class="menu-toggle" type="button" onclick="toggleSidebar(true)">☰</button>
      <strong>OpenAI</strong>
      <span style="font-size:12px;color:var(--accent);">Online</span>
    </header>

    <section class="content" id="contentArea">
      <div class="hero" id="heroSection">
        <div class="orb-wrap">
          <div class="orb"></div>
          <div class="orb-inner"></div>
          <span class="hat" aria-hidden="true">🎅</span>
        </div>
        <h1>Olá, eu sou a OpenAI</h1>
        <p class="hero-lead">Pergunte qualquer coisa, peça ideias, resumos ou códigos para começar uma conversa.</p>
        <p class="hero-note">Aviso: configure a variável de ambiente de API no Render para respostas reais do modelo.</p>

        <div class="suggestions">
          <button class="sug-card" type="button" onclick="useSuggestion('Me dê 5 ideias criativas e acessíveis para o fim de ano.')">
            <span class="sug-tag">Celebração</span>
            <span class="sug-text">Me dê 5 ideias criativas e acessíveis para o fim de ano.</span>
          </button>
          <button class="sug-card" type="button" onclick="useSuggestion('Explique como funciona uma rede neural com analogias simples.')">
            <span class="sug-tag">Aprender</span>
            <span class="sug-text">Explique como funciona uma rede neural com analogias simples.</span>
          </button>
          <button class="sug-card" type="button" onclick="useSuggestion('Escreva em Python um jogo da forca simples para rodar no terminal.')">
            <span class="sug-tag">Código</span>
            <span class="sug-text">Escreva em Python um jogo da forca simples para rodar no terminal.</span>
          </button>
        </div>
      </div>

      <div class="msg-stream" id="msgStream"></div>
    </section>

    <div class="composer-wrap">
      <form class="composer-box" onsubmit="sendMessage(event)">
        <input type="text" id="promptInput" placeholder="Pergunte qualquer coisa à OpenAI..." autocomplete="off" required>
        <button class="send-circle" type="submit" aria-label="Enviar">➤</button>
      </form>
      <div class="composer-hint">Enter envia • A OpenAI pode cometer erros, confira informações importantes.</div>
    </div>
  </main>
</div>

<audio id="bgAudio" loop>
  <source src="/static/natal.mp3" type="audio/mpeg">
</audio>

<script>
  const KEY_CHATS = "openai_app_chats_v1";
  const KEY_THEME = "openai_app_theme_v1";

  let chats = [];
  let currentId = null;
  let audioPlaying = false;

  function toggleSidebar(open) {
    document.getElementById("sidebar").classList.toggle("open", open);
    document.getElementById("backdrop").classList.toggle("open", open);
  }

  function toggleThemeDrawer() {
    document.getElementById("themeDrawer").classList.toggle("open");
  }

  function setTheme(theme) {
    document.body.setAttribute("data-theme", theme);
    localStorage.setItem(KEY_THEME, theme);
    document.querySelectorAll(".theme-pill").forEach(btn => {
      btn.classList.toggle("active", btn.getAttribute("data-theme") === theme);
    });
  }

  function toggleMusic() {
    const audio = document.getElementById("bgAudio");
    const label = document.getElementById("musicStatus");
    if (!audioPlaying) {
      audio.play().then(() => {
        audioPlaying = true;
        label.textContent = "🎵 Música: ligada";
      }).catch(() => {
        label.textContent = "🎵 Sem static/natal.mp3";
      });
    } else {
      audio.pause();
      audioPlaying = false;
      label.textContent = "🎵 Música: desligada";
    }
  }

  function persist() {
    localStorage.setItem(KEY_CHATS, JSON.stringify(chats));
  }

  function newChat() {
    const id = Date.now();
    chats.unshift({ id, title: "Nova conversa", messages: [] });
    currentId = id;
    persist();
    render();
    toggleSidebar(false);
  }

  function clearAll() {
    if (!confirm("Apagar todas as conversas?")) return;
    chats = [];
    currentId = null;
    localStorage.removeItem(KEY_CHATS);
    newChat();
  }

  function useSuggestion(text) {
    document.getElementById("promptInput").value = text;
    document.getElementById("promptInput").focus();
  }

  function render() {
    const historyEl = document.getElementById("chatHistory");
    historyEl.innerHTML = "";
    chats.forEach(c => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "history-item" + (c.id === currentId ? " active" : "");
      btn.textContent = c.title;
      btn.onclick = () => {
        currentId = c.id;
        render();
        toggleSidebar(false);
      };
      historyEl.appendChild(btn);
    });

    const activeChat = chats.find(c => c.id === currentId);
    const hasMessages = activeChat && activeChat.messages.length > 0;
    document.getElementById("heroSection").style.display = hasMessages ? "none" : "flex";

    const stream = document.getElementById("msgStream");
    stream.classList.toggle("active", Boolean(hasMessages));
    stream.innerHTML = "";

    if (hasMessages) {
      activeChat.messages.forEach(m => {
        const line = document.createElement("div");
        line.className = "msg-line " + m.role;
        const bubble = document.createElement("div");
        bubble.className = "bubble";
        bubble.textContent = m.text;
        line.appendChild(bubble);
        stream.appendChild(line);
      });
      const area = document.getElementById("contentArea");
      area.scrollTop = area.scrollHeight;
    }
  }

  async function sendMessage(e) {
    e.preventDefault();
    const input = document.getElementById("promptInput");
    const text = input.value.trim();
    if (!text) return;
    input.value = "";

    if (!currentId) {
      currentId = Date.now();
      chats.unshift({ id: currentId, title: text.slice(0, 30), messages: [] });
    }
    const chat = chats.find(c => c.id === currentId);
    if (chat.title === "Nova conversa") chat.title = text.slice(0, 30);

    chat.messages.push({ role: "user", text });
    persist();
    render();

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: chat.messages, mensagem: text })
      });
      const data = await res.json();
      chat.messages.push({ role: "ai", text: data.resposta || "Sem resposta." });
    } catch {
      chat.messages.push({ role: "ai", text: "Erro ao conectar com o servidor." });
    }

    persist();
    render();
  }

  (function init() {
    setTheme(localStorage.getItem(KEY_THEME) || "escuro");
    try {
      const saved = JSON.parse(localStorage.getItem(KEY_CHATS) || "[]");
      if (Array.isArray(saved) && saved.length > 0) {
        chats = saved;
        currentId = chats[0].id;
      }
    } catch {
      chats = [];
    }
    if (chats.length === 0) newChat();
    else render();
  })();
</script>
</body>
</html>
"""

def call_external_api(messages, fallback_msg):
    if not AI_API_KEY:
        return (
            f'Modo demonstração ativo para: "{fallback_msg}". '
            "Para respostas reais, adicione AI_API_KEY (ou OPENAI_API_KEY) nas variáveis de ambiente do Render."
        )

    formatted = [
        {"role": "assistant" if m.get("role") == "ai" else "user", "content": str(m.get("text", ""))}
        for m in messages[-12:]
        if m.get("text")
    ]
    if not formatted:
        formatted = [{"role": "user", "content": fallback_msg}]

    payload = json.dumps({
        "model": AI_MODEL,
        "messages": formatted
    }).encode("utf-8")

    req = urllib.request.Request(
        AI_API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {AI_API_KEY}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            choices = data.get("choices") or []
            if choices and choices[0].get("message", {}).get("content"):
                return choices[0]["message"]["content"].strip()
            return "A API respondeu sem conteúdo de texto."
    except urllib.error.HTTPError as err:
        return f"Erro HTTP {err.code} ao consultar a API."
    except Exception:
        return "Não foi possível completar a requisição na API agora."

@app.route("/")
def index():
    model_label = AI_MODEL if AI_API_KEY else "demo-local"
    return render_template_string(HTML_PAGE, model_name=model_label)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("mensagem") or "").strip()
    msgs = data.get("messages") or []
    if not msg:
        return jsonify({"resposta": "Envie uma mensagem para começar."})
    reply = call_external_api(msgs, msg)
    return jsonify({"resposta": reply})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
