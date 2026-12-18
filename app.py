from flask import Flask, render_template_string, request, jsonify
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave-secreta-openai-2026")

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
    --bg: #0a0d14;
    --bg-grad: radial-gradient(circle at 85% 0%, rgba(16, 185, 129, 0.12), transparent 45%),
               radial-gradient(circle at 10% 100%, rgba(56, 189, 248, 0.08), transparent 45%);
    --panel: rgba(16, 21, 32, 0.88);
    --panel-solid: #111622;
    --surface: rgba(255, 255, 255, 0.045);
    --surface-hover: rgba(255, 255, 255, 0.09);
    --text: #f1f5f9;
    --muted: #94a3b8;
    --border: rgba(148, 163, 184, 0.14);
    --accent: #10b981;
    --accent-2: #34d399;
    --accent-glow: rgba(16, 185, 129, 0.35);
    --accent-text: #041d14;
    --user-bg: linear-gradient(135deg, #10b981, #059669);
    --user-text: #ffffff;
    --ai-bg: rgba(255, 255, 255, 0.05);
    --danger: #f87171;
    --danger-bg: rgba(239, 68, 68, 0.12);
    --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
  }

  body[data-theme="azul"] {
    --bg: #061124;
    --bg-grad: radial-gradient(circle at 85% 0%, rgba(56, 189, 248, 0.18), transparent 48%),
               radial-gradient(circle at 10% 100%, rgba(37, 99, 235, 0.14), transparent 48%);
    --panel: rgba(9, 22, 46, 0.9);
    --panel-solid: #0a1833;
    --accent: #38bdf8;
    --accent-2: #60a5fa;
    --accent-glow: rgba(56, 189, 248, 0.35);
    --accent-text: #031524;
    --user-bg: linear-gradient(135deg, #0ea5e9, #2563eb);
    --ai-bg: rgba(56, 189, 248, 0.07);
    --border: rgba(56, 189, 248, 0.18);
  }

  body[data-theme="neon"] {
    --bg: #080412;
    --bg-grad: radial-gradient(circle at 85% 0%, rgba(232, 121, 249, 0.2), transparent 48%),
               radial-gradient(circle at 10% 100%, rgba(124, 58, 237, 0.18), transparent 48%);
    --panel: rgba(16, 8, 34, 0.9);
    --panel-solid: #120926;
    --accent: #e879f9;
    --accent-2: #c084fc;
    --accent-glow: rgba(232, 121, 249, 0.45);
    --accent-text: #22042b;
    --user-bg: linear-gradient(135deg, #d946ef, #7c3aed);
    --ai-bg: rgba(232, 121, 249, 0.07);
    --border: rgba(232, 121, 249, 0.24);
  }

  body[data-theme="natalino"] {
    --bg: #150608;
    --bg-grad: radial-gradient(circle at 85% 0%, rgba(34, 197, 94, 0.14), transparent 48%),
               radial-gradient(circle at 10% 100%, rgba(220, 38, 38, 0.16), transparent 48%);
    --panel: rgba(28, 9, 12, 0.92);
    --panel-solid: #210b0e;
    --accent: #22c55e;
    --accent-2: #facc15;
    --accent-glow: rgba(34, 197, 94, 0.35);
    --accent-text: #041d0e;
    --user-bg: linear-gradient(135deg, #dc2626, #991b1b);
    --ai-bg: rgba(255, 255, 255, 0.055);
    --border: rgba(250, 204, 21, 0.2);
  }

  body[data-theme="claro"] {
    --bg: #f1f5f9;
    --bg-grad: radial-gradient(circle at 85% 0%, rgba(16, 185, 129, 0.1), transparent 45%),
               radial-gradient(circle at 10% 100%, rgba(14, 165, 233, 0.08), transparent 45%);
    --panel: rgba(255, 255, 255, 0.92);
    --panel-solid: #ffffff;
    --surface: rgba(15, 23, 42, 0.045);
    --surface-hover: rgba(15, 23, 42, 0.085);
    --text: #0f172a;
    --muted: #64748b;
    --border: rgba(15, 23, 42, 0.1);
    --accent: #059669;
    --accent-2: #10b981;
    --accent-glow: rgba(5, 150, 105, 0.22);
    --accent-text: #ffffff;
    --user-bg: linear-gradient(135deg, #10b981, #059669);
    --user-text: #ffffff;
    --ai-bg: #ffffff;
    --danger: #dc2626;
    --danger-bg: rgba(220, 38, 38, 0.08);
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
    transition: background-color 0.4s var(--ease-spring), color 0.3s ease;
    overflow: hidden;
  }

  /* --- TELA DE CARREGAMENTO --- */
  #loader {
    position: fixed;
    inset: 0;
    z-index: 9999;
    background: #070a10;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 18px;
    transition: opacity 0.55s var(--ease-spring), visibility 0.55s ease;
  }
  #loader.hide {
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
  }
  .loader-wrap {
    position: relative;
    width: 60px;
    height: 60px;
  }
  .loader-ring, .loader-ring-2 {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    border: 3px solid transparent;
  }
  .loader-ring {
    border-top-color: #10b981;
    border-right-color: #38bdf8;
    animation: spin 1s linear infinite;
  }
  .loader-ring-2 {
    inset: 8px;
    border-bottom-color: #34d399;
    border-left-color: rgba(56, 189, 248, 0.5);
    animation: spinReverse 0.8s linear infinite;
  }
  .loader-brand {
    font-size: 20px;
    font-weight: 700;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #10b981, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: pulseSoft 1.6s ease-in-out infinite;
  }

  /* --- LAYOUT --- */
  .app {
    display: flex;
    height: 100dvh;
    width: 100%;
    position: relative;
    overflow: hidden;
  }

  /* --- SIDEBAR --- */
  .sidebar {
    width: 280px;
    flex-shrink: 0;
    background: var(--panel);
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border-right: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    padding: 18px 14px;
    gap: 10px;
    z-index: 30;
    transition: transform 0.35s var(--ease-spring), background 0.35s ease;
  }

  .sidebar-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 2px 6px 14px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 4px;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: -0.03em;
  }

  .brand-icon {
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: var(--user-bg);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 14px var(--accent-glow);
    color: #fff;
  }

  .icon-btn {
    width: 36px;
    height: 36px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: transform 0.2s var(--ease-spring), background 0.2s ease, border-color 0.2s ease;
  }
  .icon-btn:hover {
    background: var(--surface-hover);
    border-color: var(--accent);
    transform: translateY(-1px);
  }
  .icon-btn:active {
    transform: scale(0.92);
  }

  .close-btn {
    display: none;
  }

  /* --- BOTÕES COM ANIMAÇÃO --- */
  .action-btn {
    position: relative;
    overflow: hidden;
    width: 100%;
    padding: 11px 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: inherit;
    font-size: 13.5px;
    font-weight: 500;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 10px;
    transition: transform 0.22s var(--ease-spring), background 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
  }
  .action-btn svg {
    width: 17px;
    height: 17px;
    flex-shrink: 0;
    opacity: 0.9;
  }
  .action-btn:hover {
    background: var(--surface-hover);
    border-color: var(--accent);
    transform: translateY(-1.5px);
  }
  .action-btn:active {
    transform: scale(0.97);
  }

  .action-btn.primary {
    background: var(--user-bg);
    color: #fff;
    border-color: transparent;
    font-weight: 600;
    box-shadow: 0 6px 20px var(--accent-glow);
  }
  .action-btn.primary::after {
    content: "";
    position: absolute;
    top: 0;
    left: -100%;
    width: 60%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.28), transparent);
    transition: left 0.6s ease;
  }
  .action-btn.primary:hover::after {
    left: 140%;
  }
  .action-btn.primary:hover {
    box-shadow: 0 8px 26px var(--accent-glow);
    filter: brightness(1.06);
  }

  .action-btn.danger {
    color: var(--danger);
    background: var(--danger-bg);
    border-color: rgba(239, 68, 68, 0.2);
  }
  .action-btn.danger:hover {
    border-color: var(--danger);
    background: rgba(239, 68, 68, 0.18);
  }

  /* --- PAINEL DE TEMAS ANIMADO --- */
  .theme-panel {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    max-height: 0;
    opacity: 0;
    overflow: hidden;
    padding: 0 8px;
    border-radius: 12px;
    background: rgba(0, 0, 0, 0.16);
    border: 1px solid transparent;
    transition: max-height 0.35s var(--ease-spring), opacity 0.25s ease, padding 0.3s ease, border-color 0.3s ease;
  }
  .theme-panel.open {
    max-height: 180px;
    opacity: 1;
    padding: 8px;
    border-color: var(--border);
  }

  .theme-option {
    padding: 8px 10px;
    border-radius: 9px;
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-family: inherit;
    font-size: 12px;
    font-weight: 500;
    cursor: pointer;
    transition: transform 0.2s var(--ease-spring), background 0.2s ease, color 0.2s ease, border-color 0.2s ease;
  }
  .theme-option:hover {
    transform: translateY(-1px);
    border-color: var(--accent);
  }
  .theme-option:active {
    transform: scale(0.94);
  }
  .theme-option.active {
    background: var(--accent);
    color: var(--accent-text);
    border-color: transparent;
    font-weight: 600;
    box-shadow: 0 4px 12px var(--accent-glow);
  }
  .theme-option:last-child:nth-child(odd) {
    grid-column: span 2;
  }

  .section-title {
    margin-top: 8px;
    padding: 0 6px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted);
  }

  .chat-list {
    flex: 1;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding-right: 2px;
  }

  .chat-item {
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid transparent;
    background: transparent;
    color: var(--muted);
    font-family: inherit;
    font-size: 13px;
    font-weight: 500;
    text-align: left;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    transition: all 0.2s var(--ease-spring);
  }
  .chat-item:hover {
    background: var(--surface);
    color: var(--text);
    transform: translateX(3px);
  }
  .chat-item.active {
    background: var(--surface-hover);
    color: var(--text);
    border-color: var(--border);
  }

  /* --- ÁREA PRINCIPAL --- */
  .main {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    height: 100dvh;
  }

  .topbar {
    height: 60px;
    flex-shrink: 0;
    padding: 0 18px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--panel);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border-bottom: 1px solid var(--border);
  }

  .topbar-left {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .topbar-title {
    font-size: 15px;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-size: 12px;
    font-weight: 600;
    color: var(--accent);
    background: var(--surface);
    border: 1px solid var(--border);
    padding: 5px 12px;
    border-radius: 999px;
    flex-shrink: 0;
  }
  .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 10px var(--accent-glow);
    animation: pulseDot 2s ease-in-out infinite;
  }

  /* --- MENSAGENS --- */
  .messages {
    flex: 1;
    overflow-y: auto;
    padding: 22px 16px 14px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    scroll-behavior: smooth;
  }

  .msg-row {
    width: 100%;
    max-width: 800px;
    margin: 0 auto;
    display: flex;
    animation: msgIn 0.35s var(--ease-spring) both;
  }
  .msg-row.user {
    justify-content: flex-end;
  }
  .msg-row.ai {
    justify-content: flex-start;
  }

  .bubble {
    max-width: min(84%, 620px);
    padding: 13px 17px;
    border-radius: 18px;
    font-size: 14.5px;
    line-height: 1.55;
    border: 1px solid var(--border);
    overflow-wrap: anywhere;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.14);
  }
  .msg-row.user .bubble {
    background: var(--user-bg);
    color: var(--user-text);
    border-color: transparent;
    border-bottom-right-radius: 5px;
  }
  .msg-row.ai .bubble {
    background: var(--ai-bg);
    color: var(--text);
    border-bottom-left-radius: 5px;
    backdrop-filter: blur(12px);
  }

  /* --- INDICADOR DIGITANDO --- */
  .typing {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 2px;
  }
  .typing span {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--accent);
    animation: typingBounce 1.2s ease-in-out infinite;
  }
  .typing span:nth-child(2) { animation-delay: 0.15s; }
  .typing span:nth-child(3) { animation-delay: 0.3s; }

  /* --- COMPOSER --- */
  .composer-area {
    flex-shrink: 0;
    padding: 12px 16px 18px;
    background: linear-gradient(to top, var(--bg) 60%, transparent);
  }

  .composer {
    max-width: 800px;
    margin: 0 auto;
    display: flex;
    align-items: center;
    gap: 10px;
    background: var(--panel);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 7px 7px 7px 18px;
    box-shadow: 0 10px 32px rgba(0, 0, 0, 0.25);
    transition: border-color 0.25s ease, box-shadow 0.25s ease, transform 0.25s var(--ease-spring);
  }
  .composer:focus-within {
    border-color: var(--accent);
    box-shadow: 0 10px 36px var(--accent-glow);
    transform: translateY(-1px);
  }

  .composer input {
    flex: 1;
    min-width: 0;
    border: none;
    outline: none;
    background: transparent;
    color: var(--text);
    font-family: inherit;
    font-size: 14.5px;
    padding: 9px 0;
  }
  .composer input::placeholder {
    color: var(--muted);
  }

  .send-btn {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    border: none;
    background: var(--user-bg);
    color: #fff;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    box-shadow: 0 4px 16px var(--accent-glow);
    transition: transform 0.2s var(--ease-spring), filter 0.2s ease;
  }
  .send-btn:hover {
    filter: brightness(1.1);
    transform: scale(1.05);
  }
  .send-btn:active {
    transform: scale(0.9);
  }

  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.55);
    backdrop-filter: blur(4px);
    z-index: 20;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.3s ease;
  }
  .backdrop.open {
    opacity: 1;
    pointer-events: auto;
  }

  /* --- KEYFRAMES --- */
  @keyframes spin { to { transform: rotate(360deg); } }
  @keyframes spinReverse { to { transform: rotate(-360deg); } }
  @keyframes pulseSoft {
    0%, 100% { opacity: 0.7; }
    50% { opacity: 1; }
  }
  @keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 1; }
    50% { transform: scale(1.35); opacity: 0.65; }
  }
  @keyframes msgIn {
    from { opacity: 0; transform: translateY(12px) scale(0.98); }
    to { opacity: 1; transform: translateY(0) scale(1); }
  }
  @keyframes typingBounce {
    0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
    30% { transform: translateY(-5px); opacity: 1; }
  }

  @media (max-width: 820px) {
    .sidebar {
      position: fixed;
      top: 0;
      bottom: 0;
      left: 0;
      width: 84%;
      max-width: 300px;
      transform: translateX(-100%);
    }
    .sidebar.open {
      transform: translateX(0);
    }
    .close-btn {
      display: inline-flex;
    }
    .bubble {
      max-width: 90%;
    }
  }
</style>
</head>
<body data-theme="escuro">

<div id="loader">
  <div class="loader-wrap">
    <div class="loader-ring"></div>
    <div class="loader-ring-2"></div>
  </div>
  <div class="loader-brand">OpenAI</div>
</div>

<div class="app">
  <div class="backdrop" id="backdrop" onclick="setSidebar(false)"></div>

  <aside class="sidebar" id="sidebar">
    <div class="sidebar-header">
      <div class="brand">
        <div class="brand-icon">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L14.5 9.5L22 12L14.5 14.5L12 22L9.5 14.5L2 12L9.5 9.5L12 2Z"/></svg>
        </div>
        OpenAI
      </div>
      <button class="icon-btn close-btn" type="button" onclick="setSidebar(false)" aria-label="Fechar menu">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M18 6L6 18M6 6l12 12"/></svg>
      </button>
    </div>

    <button class="action-btn primary" type="button" onclick="novaConversa()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>
      Nova conversa
    </button>

    <button class="action-btn" type="button" onclick="toggleThemes()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/></svg>
      Mudar tema
    </button>
    <div class="theme-panel open" id="themePanel">
      <button class="theme-option" type="button" data-t="azul" onclick="selectTheme('azul')">Azul marinho</button>
      <button class="theme-option" type="button" data-t="neon" onclick="selectTheme('neon')">Neon</button>
      <button class="theme-option active" type="button" data-t="escuro" onclick="selectTheme('escuro')">Escuro</button>
      <button class="theme-option" type="button" data-t="natalino" onclick="selectTheme('natalino')">Natalino</button>
      <button class="theme-option" type="button" data-t="claro" onclick="selectTheme('claro')">Claro</button>
    </div>

    <button class="action-btn" type="button" id="musicBtn" onclick="toggleMusic()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>
      <span id="musicLabel">Tocar música</span>
    </button>

    <button class="action-btn danger" type="button" onclick="apagarTudo()">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/></svg>
      Apagar tudo
    </button>

    <div class="section-title">Suas conversas</div>
    <div class="chat-list" id="chatList"></div>
  </aside>

  <div class="main">
    <header class="topbar">
      <div class="topbar-left">
        <button class="icon-btn" type="button" onclick="setSidebar(true)" aria-label="Abrir menu">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
        </button>
        <div class="topbar-title" id="topbarTitle">Nova conversa</div>
      </div>
      <div class="badge"><span class="status-dot"></span> Online</div>
    </header>

    <div class="messages" id="messages"></div>

    <div class="composer-area">
      <form class="composer" onsubmit="enviarMensagem(event)">
        <input type="text" id="msgInput" placeholder="Pergunte qualquer coisa..." autocomplete="off" required>
        <button class="send-btn" type="submit" aria-label="Enviar">
          <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
        </button>
      </form>
    </div>
  </div>
</div>

<audio id="bgMusic" loop>
  <source src="/static/natal.mp3" type="audio/mpeg">
</audio>

<script>
  const STORAGE_CHATS = "openai_chats_v3";
  const STORAGE_THEME = "openai_theme_v3";

  let chats = [];
  let activeId = null;
  let playingMusic = false;

  window.addEventListener("load", () => {
    setTimeout(() => {
      document.getElementById("loader").classList.add("hide");
    }, 550);
  });

  function setSidebar(open) {
    document.getElementById("sidebar").classList.toggle("open", open);
    document.getElementById("backdrop").classList.toggle("open", open);
  }

  function toggleThemes() {
    document.getElementById("themePanel").classList.toggle("open");
  }

  function selectTheme(theme) {
    document.body.setAttribute("data-theme", theme);
    localStorage.setItem(STORAGE_THEME, theme);
    document.querySelectorAll(".theme-option").forEach(btn => {
      btn.classList.toggle("active", btn.getAttribute("data-t") === theme);
    });
  }

  function toggleMusic() {
    const audio = document.getElementById("bgMusic");
    const label = document.getElementById("musicLabel");
    if (!playingMusic) {
      audio.play().then(() => {
        playingMusic = true;
        label.textContent = "Pausar música";
      }).catch(() => {
        label.textContent = "Sem static/natal.mp3";
      });
    } else {
      audio.pause();
      playingMusic = false;
      label.textContent = "Tocar música";
    }
  }

  function saveChats() {
    localStorage.setItem(STORAGE_CHATS, JSON.stringify(chats));
  }

  function createInitialChat() {
    const id = Date.now();
    chats = [{
      id,
      title: "Nova conversa",
      messages: [{ role: "ai", text: "Nova conversa iniciada! Pode mandar sua pergunta." }]
    }];
    activeId = id;
    saveChats();
  }

  function novaConversa() {
    const id = Date.now();
    chats.unshift({
      id,
      title: "Nova conversa",
      messages: [{ role: "ai", text: "Nova conversa iniciada! Pode mandar sua pergunta." }]
    });
    activeId = id;
    saveChats();
    renderAll();
    setSidebar(false);
  }

  function apagarTudo() {
    if (!confirm("Deseja apagar todas as conversas?")) return;
    chats = [];
    activeId = null;
    localStorage.removeItem(STORAGE_CHATS);
    createInitialChat();
    renderAll();
    setSidebar(false);
  }

  function renderChats() {
    const list = document.getElementById("chatList");
    list.innerHTML = "";
    chats.forEach(chat => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chat-item" + (chat.id === activeId ? " active" : "");
      btn.textContent = chat.title;
      btn.onclick = () => {
        activeId = chat.id;
        renderAll();
        setSidebar(false);
      };
      list.appendChild(btn);
    });
  }

  function appendBubble(role, text, isTyping = false) {
    const container = document.getElementById("messages");
    const row = document.createElement("div");
    row.className = "msg-row " + role;
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    if (isTyping) {
      row.id = "typingIndicator";
      bubble.innerHTML = '<div class="typing"><span></span><span></span><span></span></div>';
    } else {
      bubble.textContent = text;
    }
    row.appendChild(bubble);
    container.appendChild(row);
    container.scrollTop = container.scrollHeight;
  }

  function renderMessages() {
    const container = document.getElementById("messages");
    container.innerHTML = "";
    const current = chats.find(c => c.id === activeId);
    document.getElementById("topbarTitle").textContent = current ? current.title : "OpenAI";
    if (!current) return;
    current.messages.forEach(m => appendBubble(m.role, m.text));
  }

  function renderAll() {
    renderChats();
    renderMessages();
  }

  async function enviarMensagem(event) {
    event.preventDefault();
    const input = document.getElementById("msgInput");
    const text = input.value.trim();
    if (!text) return;

    input.value = "";
    const current = chats.find(c => c.id === activeId);
    if (!current) return;

    if (current.title === "Nova conversa") {
      current.title = text.slice(0, 32);
      document.getElementById("topbarTitle").textContent = current.title;
    }

    current.messages.push({ role: "user", text });
    saveChats();
    renderChats();
    appendBubble("user", text);
    appendBubble("ai", "", true);

    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensagem: text })
      });
      const data = await resp.json();
      const reply = data.resposta || "Não foi possível gerar uma resposta agora.";
      setTimeout(() => {
        const indicator = document.getElementById("typingIndicator");
        if (indicator) indicator.remove();
        current.messages.push({ role: "ai", text: reply });
        saveChats();
        appendBubble("ai", reply);
      }, 450);
    } catch (err) {
      const indicator = document.getElementById("typingIndicator");
      if (indicator) indicator.remove();
      current.messages.push({ role: "ai", text: "Erro de comunicação com o servidor." });
      saveChats();
      appendBubble("ai", "Erro de comunicação com o servidor.");
    }
  }

  (function init() {
    const savedTheme = localStorage.getItem(STORAGE_THEME) || "escuro";
    selectTheme(savedTheme);

    try {
      const raw = localStorage.getItem(STORAGE_CHATS);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed) && parsed.length > 0) {
          chats = parsed;
          activeId = chats[0].id;
        }
      }
    } catch (e) {
      chats = [];
    }

    if (chats.length === 0) {
      createInitialChat();
    }

    renderAll();
  })();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("mensagem") or "").strip()
    if not msg:
        return jsonify({"resposta": "Envie uma mensagem para começar."})
    return jsonify({"resposta": f'Recebi sua mensagem: "{msg}". Como posso ajudar agora?'})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
