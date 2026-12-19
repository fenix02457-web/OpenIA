import os
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

# Banco de dados em memória (exemplo).
# Para salvar permanentemente no Render, você pode conectar um PostgreSQL gratuito ou SQLite depois.
SCRIPTS_DB = [
    {
        "id": 1,
        "title": "Universal Speed & Jump Boost",
        "game": "Universal",
        "category": "Utilitários",
        "author": "DevHub",
        "views": "12.4k",
        "verified": True,
        "description": "Ajusta a velocidade de caminhada e a altura do pulo do personagem de forma simples e segura.",
        "code": """-- Universal Speed & Jump Boost
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local character = player.Character or player.CharacterAdded:Wait()
local humanoid = character:WaitForChild("Humanoid")

humanoid.WalkSpeed = 32
humanoid.JumpPower = 75

print("Boost ativado com sucesso!")""",
    },
    {
        "id": 2,
        "title": "Sistema de Dia e Noite Suave",
        "game": "Studio / Mapa",
        "category": "Studio",
        "author": "LuauMaster",
        "views": "8.1k",
        "verified": True,
        "description": "Script para Roblox Studio que faz a transição contínua de horário no Lighting do seu jogo.",
        "code": """-- Ciclo Dia e Noite (Coloque em ServerScriptService)
local Lighting = game:GetService("Lighting")
local speed = 0.05 -- Quanto maior, mais rápido o tempo passa

while true do
    Lighting.ClockTime = (Lighting.ClockTime + speed) % 24
    task.wait(0.1)
end""",
    },
    {
        "id": 3,
        "title": "Bloco que Dá Velocidade (Pad)",
        "game": "Obby / Parkour",
        "category": "Obby",
        "author": "ObbyCreator",
        "views": "5.9k",
        "verified": False,
        "description": "Faz qualquer peça (Part) aumentar a velocidade do jogador quando ele pisar nela.",
        "code": """-- Coloque este Script dentro da Part desejada
local pad = script.Parent
local boostSpeed = 50
local normalSpeed = 16
local duration = 3

local debounce = {}

pad.Touched:Connect(function(hit)
    local character = hit.Parent
    local humanoid = character:FindFirstChild("Humanoid")
    if humanoid and not debounce[character] then
        debounce[character] = true
        humanoid.WalkSpeed = boostSpeed
        task.wait(duration)
        humanoid.WalkSpeed = normalSpeed
        debounce[character] = nil
    end
end)""",
    },
    {
        "id": 4,
        "title": "Notificação Customizada (UI)",
        "game": "Universal",
        "category": "Interface",
        "author": "UIWizard",
        "views": "15.2k",
        "verified": True,
        "description": "Envia uma notificação nativa no canto inferior direito da tela do jogador.",
        "code": """-- Notificação nativa do Roblox (LocalScript)
local StarterGui = game:GetService("StarterGui")

StarterGui:SetCore("SendNotification", {
    Title = "Bem-vindo!";
    Text = "Obrigado por jogar nosso jogo.";
    Duration = 5;
})""",
    },
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BloxScripts • Hub Moderno de Scripts Roblox</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        body {
            font-family: 'Inter', sans-serif;
            background-color: #09090b;
            background-image: 
                radial-gradient(at 0% 0%, rgba(124, 58, 237, 0.14) 0px, transparent 50%),
                radial-gradient(at 100% 0%, rgba(59, 130, 246, 0.12) 0px, transparent 50%);
            color: #f4f4f5;
        }
        code, pre { font-family: 'JetBrains Mono', monospace; }
        .glass {
            background: rgba(24, 24, 27, 0.65);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        .glass-hover:hover {
            border-color: rgba(139, 92, 246, 0.5);
            transform: translateY(-2px);
        }
    </style>
</head>
<body class="min-h-screen flex flex-col">

    <!-- Navbar -->
    <nav class="sticky top-0 z-40 glass border-b border-white/10">
        <div class="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
            <div class="flex items-center gap-3">
                <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-violet-600 to-blue-500 flex items-center justify-center shadow-lg shadow-violet-600/20">
                    <i class="fa-solid fa-code text-white text-sm"></i>
                </div>
                <span class="font-extrabold text-xl tracking-tight">Blox<span class="text-violet-400">Scripts</span></span>
            </div>
            <button onclick="openSubmitModal()" class="bg-violet-600 hover:bg-violet-500 transition px-4 py-2 rounded-xl text-sm font-semibold flex items-center gap-2 shadow-lg shadow-violet-600/25">
                <i class="fa-solid fa-plus"></i>
                <span>Enviar Script</span>
            </button>
        </div>
    </nav>

    <!-- Hero -->
    <header class="max-w-6xl mx-auto px-4 pt-12 pb-8 text-center">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full glass text-xs font-medium text-violet-300 mb-5">
            <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
            Scripts Luau atualizados e organizados
        </div>
        <h1 class="text-4xl md:text-5xl font-extrabold tracking-tight mb-4">
            Encontre os melhores <span class="bg-gradient-to-r from-violet-400 to-blue-400 bg-clip-text text-transparent">scripts para Roblox</span>
        </h1>
        <p class="text-zinc-400 max-w-2xl mx-auto text-sm md:text-base mb-8">
            Biblioteca rápida, limpa e profissional para desenvolvedores e criadores no Roblox Studio. Pesquise, visualize e copie em um clique.
        </p>

        <!-- Search & Filters -->
        <div class="max-w-2xl mx-auto relative mb-6">
            <i class="fa-solid fa-magnifying-glass absolute left-4 top-1/2 -translate-y-1/2 text-zinc-400"></i>
            <input id="searchInput" type="text" placeholder="Buscar por nome, jogo ou autor..." 
                class="w-full glass rounded-2xl py-3.5 pl-11 pr-4 text-sm text-white placeholder-zinc-500 focus:outline-none focus:border-violet-500 transition">
        </div>

        <div id="categoryFilters" class="flex flex-wrap justify-center gap-2">
            <button data-cat="Todos" class="cat-btn active px-4 py-1.5 rounded-full text-xs font-semibold bg-violet-600 text-white transition">Todos</button>
            <button data-cat="Utilitários" class="cat-btn px-4 py-1.5 rounded-full text-xs font-semibold glass text-zinc-300 hover:text-white transition">Utilitários</button>
            <button data-cat="Studio" class="cat-btn px-4 py-1.5 rounded-full text-xs font-semibold glass text-zinc-300 hover:text-white transition">Studio</button>
            <button data-cat="Obby" class="cat-btn px-4 py-1.5 rounded-full text-xs font-semibold glass text-zinc-300 hover:text-white transition">Obby</button>
            <button data-cat="Interface" class="cat-btn px-4 py-1.5 rounded-full text-xs font-semibold glass text-zinc-300 hover:text-white transition">Interface</button>
        </div>
    </header>

    <!-- Scripts Grid -->
    <main class="max-w-6xl mx-auto px-4 pb-16 flex-1 w-full">
        <div id="scriptsGrid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5"></div>
        <div id="emptyState" class="hidden text-center py-16 text-zinc-500">
            <i class="fa-regular fa-folder-open text-4xl mb-3"></i>
            <p class="text-sm">Nenhum script encontrado para essa busca.</p>
        </div>
    </main>

    <!-- Modal: Visualizar Script -->
    <div id="viewModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 backdrop-blur-sm p-4">
        <div class="glass w-full max-w-2xl rounded-2xl overflow-hidden shadow-2xl border border-white/15">
            <div class="p-5 border-b border-white/10 flex items-start justify-between gap-4">
                <div>
                    <div class="flex items-center gap-2 mb-1">
                        <span id="modalCategory" class="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-violet-500/20 text-violet-300"></span>
                        <span id="modalGame" class="text-xs text-zinc-400"></span>
                    </div>
                    <h2 id="modalTitle" class="text-xl font-bold text-white"></h2>
                    <p id="modalDesc" class="text-sm text-zinc-400 mt-1"></p>
                </div>
                <button onclick="closeViewModal()" class="text-zinc-400 hover:text-white p-1">
                    <i class="fa-solid fa-xmark text-lg"></i>
                </button>
            </div>
            <div class="p-5 bg-zinc-950/70">
                <div class="flex items-center justify-between mb-2">
                    <span class="text-xs text-zinc-400 font-medium">Código Luau</span>
                    <button id="copyBtn" onclick="copyCurrentCode()" class="text-xs bg-violet-600 hover:bg-violet-500 text-white px-3 py-1.5 rounded-lg font-semibold flex items-center gap-1.5 transition">
                        <i class="fa-regular fa-copy"></i>
                        <span>Copiar código</span>
                    </button>
                </div>
                <pre class="bg-black/60 border border-white/10 rounded-xl p-4 overflow-x-auto text-xs text-emerald-300 leading-relaxed max-h-80"><code id="modalCode"></code></pre>
            </div>
        </div>
    </div>

    <!-- Modal: Adicionar Script -->
    <div id="submitModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 backdrop-blur-sm p-4">
        <div class="glass w-full max-w-lg rounded-2xl overflow-hidden shadow-2xl border border-white/15">
            <div class="p-5 border-b border-white/10 flex items-center justify-between">
                <h2 class="text-lg font-bold">Publicar novo script</h2>
                <button onclick="closeSubmitModal()" class="text-zinc-400 hover:text-white"><i class="fa-solid fa-xmark"></i></button>
            </div>
            <form id="submitForm" class="p-5 space-y-4">
                <div>
                    <label class="block text-xs text-zinc-400 mb-1">Título</label>
                    <input required name="title" type="text" placeholder="Ex: Sistema de Moedas" class="w-full bg-zinc-900/80 border border-white/10 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-violet-500">
                </div>
                <div class="grid grid-cols-2 gap-3">
                    <div>
                        <label class="block text-xs text-zinc-400 mb-1">Jogo / Tipo</label>
                        <input required name="game" type="text" placeholder="Ex: Universal" class="w-full bg-zinc-900/80 border border-white/10 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-violet-500">
                    </div>
                    <div>
                        <label class="block text-xs text-zinc-400 mb-1">Categoria</label>
                        <select name="category" class="w-full bg-zinc-900/80 border border-white/10 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-violet-500">
                            <option value="Utilitários">Utilitários</option>
                            <option value="Studio">Studio</option>
                            <option value="Obby">Obby</option>
                            <option value="Interface">Interface</option>
                        </select>
                    </div>
                </div>
                <div>
                    <label class="block text-xs text-zinc-400 mb-1">Descrição curta</label>
                    <input required name="description" type="text" placeholder="O que esse script faz?" class="w-full bg-zinc-900/80 border border-white/10 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-violet-500">
                </div>
                <div>
                    <label class="block text-xs text-zinc-400 mb-1">Código Luau</label>
                    <textarea required name="code" rows="5" placeholder="-- Cole seu script aqui..." class="w-full bg-zinc-900/80 border border-white/10 rounded-xl px-3 py-2 text-xs font-mono focus:outline-none focus:border-violet-500"></textarea>
                </div>
                <button type="submit" class="w-full bg-violet-600 hover:bg-violet-500 py-2.5 rounded-xl font-semibold text-sm transition">
                    Publicar Script
                </button>
            </form>
        </div>
    </div>

    <footer class="border-t border-white/10 py-6 text-center text-xs text-zinc-500">
        BloxScripts • Hospedado com Python (Flask) + Render
    </footer>

    <script>
        let allScripts = [];
        let activeCategory = 'Todos';
        let currentCode = '';

        async function loadScripts() {
            const res = await fetch('/api/scripts');
            allScripts = await res.json();
            renderScripts();
        }

        function renderScripts() {
            const query = document.getElementById('searchInput').value.toLowerCase();
            const grid = document.getElementById('scriptsGrid');
            const empty = document.getElementById('emptyState');

            const filtered = allScripts.filter(s => {
                const matchCat = activeCategory === 'Todos' || s.category === activeCategory;
                const matchSearch = s.title.toLowerCase().includes(query) || 
                                    s.game.toLowerCase().includes(query) || 
                                    s.author.toLowerCase().includes(query);
                return matchCat && matchSearch;
            });

            if (filtered.length === 0) {
                grid.innerHTML = '';
                empty.classList.remove('hidden');
                return;
            }
            empty.classList.add('hidden');

            grid.innerHTML = filtered.map(s => `
                <article class="glass glass-hover rounded-2xl p-5 flex flex-col justify-between transition duration-200 cursor-pointer" onclick="openViewModal(${s.id})">
                    <div>
                        <div class="flex items-center justify-between mb-3">
                            <span class="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-violet-500/20 text-violet-300 border border-violet-500/20">${s.category}</span>
                            <span class="text-xs text-zinc-400 flex items-center gap-1">
                                <i class="fa-regular fa-eye"></i> ${s.views}
                            </span>
                        </div>
                        <h3 class="font-bold text-base text-white mb-1 flex items-center gap-1.5">
                            ${s.title}
                            ${s.verified ? '<i class="fa-solid fa-circle-check text-blue-400 text-xs" title="Verificado"></i>' : ''}
                        </h3>
                        <p class="text-xs text-zinc-400 line-clamp-2 mb-4">${s.description}</p>
                    </div>
                    <div class="flex items-center justify-between pt-3 border-t border-white/10 text-xs text-zinc-400">
                        <span><i class="fa-solid fa-gamepad mr-1"></i>${s.game}</span>
                        <span class="text-violet-400 font-medium">Ver código →</span>
                    </div>
                </article>
            `).join('');
        }

        function openViewModal(id) {
            const s = allScripts.find(item => item.id === id);
            if (!s) return;
            currentCode = s.code;
            document.getElementById('modalCategory').textContent = s.category;
            document.getElementById('modalGame').textContent = s.game + ' • por ' + s.author;
            document.getElementById('modalTitle').textContent = s.title;
            document.getElementById('modalDesc').textContent = s.description;
            document.getElementById('modalCode').textContent = s.code;
            document.getElementById('copyBtn').innerHTML = '<i class="fa-regular fa-copy"></i><span>Copiar código</span>';
            const modal = document.getElementById('viewModal');
            modal.classList.remove('hidden');
            modal.classList.add('flex');
        }

        function closeViewModal() {
            const modal = document.getElementById('viewModal');
            modal.classList.add('hidden');
            modal.classList.remove('flex');
        }

        async function copyCurrentCode() {
            await navigator.clipboard.writeText(currentCode);
            const btn = document.getElementById('copyBtn');
            btn.innerHTML = '<i class="fa-solid fa-check"></i><span>Copiado!</span>';
            setTimeout(() => {
                btn.innerHTML = '<i class="fa-regular fa-copy"></i><span>Copiar código</span>';
            }, 2000);
        }

        function openSubmitModal() {
            const modal = document.getElementById('submitModal');
            modal.classList.remove('hidden');
            modal.classList.add('flex');
        }

        function closeSubmitModal() {
            const modal = document.getElementById('submitModal');
            modal.classList.add('hidden');
            modal.classList.remove('flex');
        }

        document.getElementById('searchInput').addEventListener('input', renderScripts);

        document.querySelectorAll('.cat-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.cat-btn').forEach(b => {
                    b.classList.remove('bg-violet-600', 'text-white');
                    b.classList.add('glass', 'text-zinc-300');
                });
                btn.classList.add('bg-violet-600', 'text-white');
                btn.classList.remove('glass', 'text-zinc-300');
                activeCategory = btn.dataset.cat;
                renderScripts();
            });
        });

        document.getElementById('submitForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const payload = Object.fromEntries(formData.entries());
            const res = await fetch('/api/scripts', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            if (res.ok) {
                e.target.reset();
                closeSubmitModal();
                loadScripts();
            }
        });

        loadScripts();
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/scripts", methods=["GET"])
def get_scripts():
    return jsonify(SCRIPTS_DB)


@app.route("/api/scripts", methods=["POST"])
def add_script():
    data = request.get_json() or {}
    new_id = max((s["id"] for s in SCRIPTS_DB), default=0) + 1
    new_script = {
        "id": new_id,
        "title": data.get("title", "Sem título").strip(),
        "game": data.get("game", "Universal").strip(),
        "category": data.get("category", "Utilitários").strip(),
        "author": "Comunidade",
        "views": "1",
        "verified": False,
        "description": data.get("description", "").strip(),
        "code": data.get("code", "").strip(),
    }
    SCRIPTS_DB.insert(0, new_script)
    return jsonify(new_script), 201


if __name__ == "__main__":
    # Render define a variável PORT automaticamente
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
