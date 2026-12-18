from flask import Flask, render_template_string, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'chave-secreta-super-segura-123')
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
    titulo = db.Column(db.String(100), nullable=False, default="Nova Conversa")
    mensagens = db.Column(db.Text, nullable=False, default="[]")
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

with app.app_context():
    db.create_all()

# --- HTML, CSS E JS EMBUTIDOS ---
HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OpenAI</title>
    <style>
        :root {
            --bg-main: #0a192f;
            --bg-sidebar: #071222;
            --bg-card: #112240;
            --text-main: #e6f1ff;
            --text-muted: #8892b0;
            --accent: #64ffda;
            --danger: #ff5f56;
            --border: rgba(255, 255, 255, 0.1);
        }

        /* TEMAS */
        body.tema-azul-marinho {
            --bg-main: #0a192f;
            --bg-sidebar: #071222;
            --bg-card: #112240;
            --text-main: #e6f1ff;
            --text-muted: #8892b0;
            --accent: #64ffda;
            --border: rgba(100, 255, 218, 0.15);
        }
        body.tema-neon {
            --bg-main: #090014;
            --bg-sidebar: #05000a;
            --bg-card: #16002b;
            --text-main: #f8f0ff;
            --text-muted: #b388ff;
            --accent: #ff00e5;
            --border: rgba(255, 0, 229, 0.35);
        }
        body.tema-escuro {
            --bg-main: #121212;
            --bg-sidebar: #0b0b0b;
            --bg-card: #1e1e1e;
            --text-main: #f1f1f1;
            --text-muted: #a0a0a0;
            --accent: #10a37f;
            --border: rgba(255, 255, 255, 0.1);
        }
        body.tema-natal {
            --bg-main: #1b0b0b;
            --bg-sidebar: #120606;
            --bg-card: #2b1111;
            --text-main: #fff5f5;
            --text-muted: #d4a3a3;
            --accent: #2ecc71;
            --border: rgba(231, 76, 60, 0.35);
        }
        body.tema-claro {
            --bg-main: #f4f6f9;
            --bg-sidebar: #e9edf3;
            --bg-card: #ffffff;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --accent: #2563eb;
            --border: rgba(0, 0, 0, 0.1);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }

        body {
            background-color: var(--bg-main);
            color: var(--text-main);
            height: 100vh;
            overflow: hidden;
            transition: background-color 0.3s, color 0.3s;
        }

        /* TELA DE CARREGAMENTO */
        #loading-screen {
            position: fixed;
            inset: 0;
            background: var(--bg-sidebar);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            z-index: 9999;
            transition: opacity 0.6s ease, visibility 0.6s;
        }
        #loading-screen.hidden {
            opacity: 0;
            visibility: hidden;
        }
        .logo-loader {
            font-size: 3rem;
            font-weight: 800;
            letter-spacing: 3px;
            color: var(--accent);
            text-shadow: 0 0 20px var(--accent);
            animation: pulse 1.4s infinite ease-in-out;
        }
        .loader-bar {
            width: 220px;
            height: 5px;
            background: rgba(255,255,255,0.1);
            border-radius: 10px;
            margin-top: 20px;
            overflow: hidden;
        }
        .loader-fill {
            height: 100%;
            width: 0%;
            background: var(--accent);
            animation: loadFill 2s forwards ease-in-out;
        }
        @keyframes pulse {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.06); opacity: 0.75; }
        }
        @keyframes loadFill {
            0% { width: 0%; }
            100% { width: 100%; }
        }

        /* LAYOUT PRINCIPAL */
        .app-container {
            display: flex;
            height: 100vh;
            width: 100%;
        }

        /* MENU LATERAL */
        .sidebar {
            width: 280px;
            background: var(--bg-sidebar);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            padding: 16px;
            gap: 12px;
        }
        .brand {
            font-size: 1.4rem;
            font-weight: bold;
            color: var(--accent);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding-bottom: 10px;
            border-bottom: 1px solid var(--border);
        }
        .btn-menu {
            width: 100%;
            padding: 10px 12px;
            background: var(--bg-card);
            color: var(--text-main);
            border: 1px solid var(--border);
            border-radius: 8px;
            cursor: pointer;
            text-align: left;
            font-size: 0.95rem;
            transition: transform 0.1s, border-color 0.2s;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .btn-menu:hover {
            border-color: var(--accent);
            transform: translateY(-1px);
        }
        .btn-danger {
            color: var(--danger);
        }
        .btn-danger:hover {
            border-color: var(--danger);
        }

        /* PAINEL DE TEMAS */
        #tema-panel {
            display: none;
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px;
            flex-direction: column;
            gap: 6px;
        }
        #tema-panel.open {
            display: flex;
        }
        .tema-opcao {
            padding: 6px 10px;
            border-radius: 6px;
            border: 1px solid var(--border);
            background: transparent;
            color: var(--text-main);
            cursor: pointer;
            text-align: left;
        }
        .tema-opcao:hover {
            border-color: var(--accent);
        }

        /* LISTA DE CONVERSAS */
        .conversas-titulo {
            font-size: 0.8rem;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-top: 8px;
        }
        .conversas-lista {
            flex: 1;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 6px;
        }
        .conversa-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 8px 10px;
            cursor: pointer;
            gap: 8px;
        }
        .conversa-item.active {
            border-color: var(--accent);
        }
        .conversa-nome {
            flex: 1;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            font-size: 0.9rem;
        }
        .btn-x {
            background: transparent;
            border: none;
            color: var(--danger);
            font-weight: bold;
            font-size: 1rem;
            cursor: pointer;
            padding: 0 4px;
        }
        .btn-x:hover {
            transform: scale(1.2);
        }

        /* ÁREA DE USUÁRIO */
        .user-box {
            border-top: 1px solid var(--border);
            padding-top: 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            font-size: 0.9rem;
        }

        /* ÁREA PRINCIPAL DO CHAT */
        .chat-area {
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100%;
        }
        .chat-messages {
            flex: 1;
            padding: 24px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }
        .msg {
            max-width: 75%;
            padding: 12px 16px;
            border-radius: 12px;
            line-height: 1.5;
            font-size: 0.95rem;
            white-space: pre-wrap;
        }
        .msg.user {
            align-self: flex-end;
            background: var(--accent);
            color: #050a14;
            font-weight: 500;
        }
        .msg.ai {
            align-self: flex-start;
            background: var(--bg-card);
            border: 1px solid var(--border);
        }

        .chat-input-bar {
            padding: 16px;
            border-top: 1px solid var(--border);
            background: var(--bg-sidebar);
            display: flex;
            gap: 10px;
        }
        .chat-input-bar input {
            flex: 1;
            padding: 12px 14px;
            border-radius: 10px;
            border: 1px solid var(--border);
            background: var(--bg-card);
            color: var(--text-main);
            outline: none;
            font-size: 0.95rem;
        }
        .chat-input-bar input:focus {
            border-color: var(--accent);
        }
        .btn-enviar {
            padding: 12px 20px;
            border-radius: 10px;
            border: none;
            background: var(--accent);
            color: #050a14;
            font-weight: bold;
            cursor: pointer;
        }

        /* MODAL DE LOGIN / CADASTRO */
        #auth-modal {
            position: fixed;
            inset: 0;
            background: rgba(0,0,0,0.75);
            display: none;
            align-items: center;
            justify-content: center;
            z-index: 5000;
        }
        #auth-modal.open {
            display: flex;
        }
        .auth-box {
            width: 340px;
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        .auth-box h2 {
            color: var(--accent);
            text-align: center;
        }
        .auth-box input {
            padding: 10px 12px;
            border-radius: 8px;
            border: 1px solid var(--border);
            background: var(--bg-main);
            color: var(--text-main);
        }
        .auth-erro {
            color: var(--danger);
            font-size: 0.85rem;
            text-align: center;
            min-height: 18px;
        }
        .auth-toggle {
            font-size: 0.85rem;
            text-align: center;
            color: var(--text-muted);
            cursor: pointer;
            text-decoration: underline;
        }

        /* RESPONSIVO */
        @media (max-width: 720px) {
            .sidebar { width: 220px; padding: 10px; }
            .msg { max-width: 90%; }
        }
    </style>
</head>
<body class="tema-azul-marinho">

    <!-- TELA DE CARREGAMENTO -->
    <div id="loading-screen">
        <div class="logo-loader">OpenAI</div>
        <div class="loader-bar"><div class="loader-fill"></div></div>
    </div>

    <!-- ÁUDIO NATALINO (coloque natal.mp3 em static/natal.mp3 se quiser música offline) -->
    <audio id="bg-music" loop>
        <source src="/static/natal.mp3" type="audio/mpeg">
    </audio>

    <!-- MODAL DE LOGIN / CADASTRO -->
    <div id="auth-modal">
        <div class="auth-box">
            <h2 id="auth-title">Entrar na conta</h2>
            <input type="text" id="auth-user" placeholder="Nome de usuário">
            <input type="password" id="auth-pass" placeholder="Senha">
            <div class="auth-erro" id="auth-erro"></div>
            <button class="btn-enviar" onclick="enviarAuth()" id="auth-btn">Entrar</button>
            <div class="auth-toggle" onclick="alternarModoAuth()" id="auth-toggle">
                Não tem conta? Criar agora
            </div>
        </div>
    </div>

    <!-- APP PRINCIPAL -->
    <div class="app-container">
        <aside class="sidebar">
            <div class="brand">
                <span>OpenAI</span>
            </div>

            <button class="btn-menu" onclick="novaConversa()">
                <span>+ Nova conversa</span>
            </button>

            <button class="btn-menu" onclick="toggleTemas()">
                <span>Mudar tema 🎨</span>
            </button>
            <div id="tema-panel">
                <button class="tema-opcao" onclick="mudarTema('tema-azul-marinho')">Azul marinho</button>
                <button class="tema-opcao" onclick="mudarTema('tema-neon')">Neon</button>
                <button class="tema-opcao" onclick="mudarTema('tema-escuro')">Escuro</button>
                <button class="tema-opcao" onclick="mudarTema('tema-natal')">Natalino</button>
                <button class="tema-opcao" onclick="mudarTema('tema-claro')">Claro</button>
            </div>

            <button class="btn-menu" onclick="toggleMusica()" id="btn-musica">
                <span>Tocar música 🎶</span>
            </button>

            <button class="btn-menu btn-danger" onclick="apagarTudo()">
                <span>Apagar tudo</span>
            </button>

            <div class="conversas-titulo">Suas conversas</div>
            <div class="conversas-lista" id="conversas-lista"></div>

            <div class="user-box">
                <span id="user-label">Convidado</span>
                <button class="btn-x" style="color: var(--accent); font-size:0.85rem;" onclick="sair()" id="btn-logout" title="Sair">Sair</button>
            </div>
        </aside>

        <main class="chat-area">
            <div class="chat-messages" id="chat-messages">
                <div class="msg ai">Olá! Eu sou a OpenAI. Como posso ajudar você hoje?</div>
            </div>
            <div class="chat-input-bar">
                <input type="text" id="chat-input" placeholder="Digite sua mensagem..." onkeydown="if(event.key==='Enter') enviarMensagem()">
                <button class="btn-enviar" onclick="enviarMensagem()">Enviar</button>
            </div>
        </main>
    </div>

    <script>
        let conversaAtualId = null;
        let modoCadastro = false;
        let usuarioLogado = {{ 'true' if usuario else 'false' }};
        let nomeUsuario = {{ (usuario|tojson) if usuario else 'null' }};
        let musicaTocando = false;

        // Tela de carregamento
        window.addEventListener('load', () => {
            const temaSalvo = localStorage.getItem('tema_openai');
            if (temaSalvo) mudarTema(temaSalvo);

            setTimeout(() => {
                document.getElementById('loading-screen').classList.add('hidden');
                atualizarUIUsuario();
                if (!usuarioLogado) {
                    abrirAuthModal();
                } else {
                    carregarConversas();
                }
            }, 2000);
        });

        // Temas
        function toggleTemas() {
            document.getElementById('tema-panel').classList.toggle('open');
        }
        function mudarTema(classe) {
            document.body.className = classe;
            localStorage.setItem('tema_openai', classe);
        }

        // Música natalina
        function toggleMusica() {
            const audio = document.getElementById('bg-music');
            const btn = document.getElementById('btn-musica');
            if (!musicaTocando) {
                audio.play().then(() => {
                    musicaTocando = true;
                    btn.innerHTML = '<span>Pausar música 🎶</span>';
                }).catch(() => {
                    alert('Adicione um arquivo de música em static/natal.mp3 para tocar!');
                });
            } else {
                audio.pause();
                musicaTocando = false;
                btn.innerHTML = '<span>Tocar música 🎶</span>';
            }
        }

        // Autenticação
        function abrirAuthModal() {
            document.getElementById('auth-modal').classList.add('open');
        }
        function fecharAuthModal() {
            document.getElementById('auth-modal').classList.remove('open');
        }
        function alternarModoAuth() {
            modoCadastro = !modoCadastro;
            document.getElementById('auth-title').innerText = modoCadastro ? 'Criar conta' : 'Entrar na conta';
            document.getElementById('auth-btn').innerText = modoCadastro ? 'Cadastrar' : 'Entrar';
            document.getElementById('auth-toggle').innerText = modoCadastro
                ? 'Já tem conta? Entrar'
                : 'Não tem conta? Criar agora';
            document.getElementById('auth-erro').innerText = '';
        }
        async function enviarAuth() {
            const username = document.getElementById('auth-user').value.trim();
            const password = document.getElementById('auth-pass').value.trim();
            const erroEl = document.getElementById('auth-erro');

            const rota = modoCadastro ? '/api/registrar' : '/api/login';
            const resp = await fetch(rota, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({username, password})
            });
            const data = await resp.json();
            if (!resp.ok) {
                erroEl.innerText = data.erro || 'Erro ao autenticar';
                return;
            }
            usuarioLogado = true;
            nomeUsuario = data.username;
            atualizarUIUsuario();
            fecharAuthModal();
            carregarConversas();
        }
        async function sair() {
            await fetch('/api/logout', {method: 'POST'});
            usuarioLogado = false;
            nomeUsuario = null;
            conversaAtualId = null;
            document.getElementById('conversas-lista').innerHTML = '';
            document.getElementById('chat-messages').innerHTML = '<div class="msg ai">Faça login para continuar conversando!</div>';
            atualizarUIUsuario();
            abrirAuthModal();
        }
        function atualizarUIUsuario() {
            document.getElementById('user-label').innerText = usuarioLogado ? nomeUsuario : 'Convidado';
            document.getElementById('btn-logout').style.display = usuarioLogado ? 'inline' : 'none';
        }

        // Conversas
        async function carregarConversas() {
            const resp = await fetch('/api/conversas');
            const lista = await resp.json();
            const container = document.getElementById('conversas-lista');
            container.innerHTML = '';

            lista.forEach(c => {
                const item = document.createElement('div');
                item.className = 'conversa-item' + (c.id === conversaAtualId ? ' active' : '');

                const nome = document.createElement('div');
                nome.className = 'conversa-nome';
                nome.innerText = c.titulo;
                nome.onclick = () => abrirConversa(c.id);

                const btnX = document.createElement('button');
                btnX.className = 'btn-x';
                btnX.innerText = 'X';
                btnX.title = 'Apagar conversa';
                btnX.onclick = (e) => {
                    e.stopPropagation();
                    apagarConversa(c.id);
                };

                item.appendChild(nome);
                item.appendChild(btnX);
                container.appendChild(item);
            });
        }

        async function abrirConversa(id) {
            const resp = await fetch(`/api/conversa/${id}`);
            if (!resp.ok) return;
            const data = await resp.json();
            conversaAtualId = data.id;
            const chat = document.getElementById('chat-messages');
            chat.innerHTML = '';
            data.mensagens.forEach(m => adicionarMensagemNaTela(m.role, m.content));
            carregarConversas();
        }

        function novaConversa() {
            conversaAtualId = null;
            document.getElementById('chat-messages').innerHTML = '<div class="msg ai">Nova conversa iniciada! Pode mandar sua pergunta.</div>';
            carregarConversas();
        }

        async function apagarConversa(id) {
            await fetch(`/api/conversa/${id}`, {method: 'DELETE'});
            if (conversaAtualId === id) novaConversa();
            else carregarConversas();
        }

        async function apagarTudo() {
            if (!usuarioLogado) return;
            if (!confirm('Tem certeza que deseja apagar todas as conversas?')) return;
            await fetch('/api/conversas/apagar_tudo', {method: 'DELETE'});
            novaConversa();
        }

        // Chat
        function adicionarMensagemNaTela(role, texto) {
            const chat = document.getElementById('chat-messages');
            const div = document.createElement('div');
            div.className = 'msg ' + role;
            div.innerText = texto;
            chat.appendChild(div);
            chat.scrollTop = chat.scrollHeight;
        }

        async function enviarMensagem() {
            if (!usuarioLogado) {
                abrirAuthModal();
                return;
            }
            const input = document.getElementById('chat-input');
            const texto = input.value.trim();
            if (!texto) return;

            input.value = '';
            adicionarMensagemNaTela('user', texto);

            const resp = await fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    mensagem: texto,
                    conversa_id: conversaAtualId
                })
            });
            const data = await resp.json();
            if (!resp.ok) {
                adicionarMensagemNaTela('ai', data.erro || 'Erro ao enviar mensagem.');
                return;
            }
            conversaAtualId = data.conversa_id;
            adicionarMensagemNaTela('ai', data.resposta);
            carregarConversas();
        }
    </script>
</body>
</html>
"""

# --- ROTAS ---
@app.route('/')
def index():
    return render_template_string(HTML_PAGE, usuario=session.get('username'))

@app.route('/api/registrar', methods=['POST'])
def registrar():
    dados = request.json
    username = dados.get('username', '').strip()
    password = dados.get('password', '').strip()

    if not username or not password:
        return jsonify({'erro': 'Preencha usuário e senha!'}), 400
    if Usuario.query.filter_by(username=username).first():
        return jsonify({'erro': 'Esse nome de usuário já existe!'}), 400

    novo = Usuario(username=username, password_hash=generate_password_hash(password))
    db.session.add(novo)
    db.session.commit()

    session['user_id'] = novo.id
    session['username'] = novo.username
    return jsonify({'sucesso': True, 'username': novo.username})

@app.route('/api/login', methods=['POST'])
def login():
    dados = request.json
    username = dados.get('username', '').strip()
    password = dados.get('password', '').strip()

    usuario = Usuario.query.filter_by(username=username).first()
    if usuario and check_password_hash(usuario.password_hash, password):
        session['user_id'] = usuario.id
        session['username'] = usuario.username
        return jsonify({'sucesso': True, 'username': usuario.username})
    return jsonify({'erro': 'Usuário ou senha incorretos!'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'sucesso': True})

@app.route('/api/conversas', methods=['GET'])
def listar_conversas():
    if 'user_id' not in session:
        return jsonify([])
    conversas = Conversa.query.filter_by(usuario_id=session['user_id']).order_by(Conversa.id.desc()).all()
    return jsonify([{'id': c.id, 'titulo': c.titulo} for c in conversas])

@app.route('/api/conversa/<int:conversa_id>', methods=['GET'])
def obter_conversa(conversa_id):
    if 'user_id' not in session:
        return jsonify({'erro': 'Não autorizado'}), 401
    conversa = Conversa.query.filter_by(id=conversa_id, usuario_id=session['user_id']).first()
    if not conversa:
        return jsonify({'erro': 'Conversa não encontrada'}), 404
    return jsonify({'id': conversa.id, 'titulo': conversa.titulo, 'mensagens': json.loads(conversa.mensagens)})

@app.route('/api/conversa/<int:conversa_id>', methods=['DELETE'])
def apagar_conversa(conversa_id):
    if 'user_id' not in session:
        return jsonify({'erro': 'Não autorizado'}), 401
    conversa = Conversa.query.filter_by(id=conversa_id, usuario_id=session['user_id']).first()
    if conversa:
        db.session.delete(conversa)
        db.session.commit()
    return jsonify({'sucesso': True})

@app.route('/api/conversas/apagar_tudo', methods=['DELETE'])
def apagar_todas_conversas():
    if 'user_id' not in session:
        return jsonify({'erro': 'Não autorizado'}), 401
    Conversa.query.filter_by(usuario_id=session['user_id']).delete()
    db.session.commit()
    return jsonify({'sucesso': True})

@app.route('/api/chat', methods=['POST'])
def chat():
    if 'user_id' not in session:
        return jsonify({'erro': 'Faça login para conversar!'}), 401

    dados = request.json
    texto_usuario = dados.get('mensagem', '').strip()
    conversa_id = dados.get('conversa_id')

    if not texto_usuario:
        return jsonify({'erro': 'Mensagem vazia'}), 400

    if not conversa_id:
        titulo = texto_usuario[:25] + "..." if len(texto_usuario) > 25 else texto_usuario
        conversa = Conversa(titulo=titulo, usuario_id=session['user_id'], mensagens="[]")
        db.session.add(conversa)
        db.session.commit()
    else:
        conversa = Conversa.query.filter_by(id=conversa_id, usuario_id=session['user_id']).first()

    resposta_ia = f"Olá, {session['username']}! Você disse: '{texto_usuario}'. Em breve vou responder com uma IA real conectada aqui!"

    historico = json.loads(conversa.mensagens)
    historico.append({'role': 'user', 'content': texto_usuario})
    historico.append({'role': 'ai', 'content': resposta_ia})
    conversa.mensagens = json.dumps(historico)
    db.session.commit()

    return jsonify({'conversa_id': conversa.id, 'titulo': conversa.titulo, 'resposta': resposta_ia})

if __name__ == '__main__':
    app.run(debug=True)
