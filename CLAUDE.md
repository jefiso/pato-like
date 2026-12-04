# Contexto do projeto: Rougue Pato

Roguelike de navegador com um pato pixelado. Arquivo único: `index.html` (HTML + CSS + JavaScript puro, canvas 2D, sem dependências).

## Regras do projeto
- Manter tudo em um único `index.html`, sem bibliotecas externas.
- Resolução lógica 320x180; o canvas é escalado para a resolução real da tela (sprites pixelados, texto nítido). Posições são arredondadas para o pixel real com `sp()` (movimento suave). Imagens de fundo dos mapas (1920x1080, JPEG embutido no último `<script>`, em `loadFundos`) são desenhadas em resolução cheia; `ferramentas/gen_bg.py` (Python, numpy + Pillow, só para desenvolvimento) gera essas imagens.
- Loop com passo fixo de 60 Hz (`update(dt)` e `render()` separados).
- Sprites são definidos como texto (função `spr`) e a paleta fica em `PAL`.
- Dados extensíveis em tabelas: `ENEMIES` (inimigos), `BIOMES` (mapas a cada 10 salas e seus chefões), `WEAPONS` (armas do pato), `BOSSES` (ordem dos chefes), `UPS` (upgrades da run), `PERM` (upgrades permanentes do Ninho), `SFX` (sons sintetizados), `MUS` (músicas).
- Curva de dificuldade concentrada na seção DIFICULDADE (`hpMul`, `enemyCount`, `spdMul`, `fireMul`, `pickEnemy`).
- Entradas (teclado, toque, controle) viram ações em `press()`: up/down/left/right/ok/back/pause/mute/n1-n3.
- localStorage só com duas chaves, sempre dentro de try/catch: `pato_best` (recorde) e `pato_save` (penas, upgrades permanentes e opções).
- Textos do jogo em português do Brasil.
- Cuidar do desempenho: evitar criar objetos pesados dentro do loop e manter o limite de partículas.

## Como testar
Abrir `index.html` no navegador (teclado: WASD/setas, Espaço quack, P/Esc pausa, M som; touch: arrastar, botão do pato para o quack, tocar no topo pausa; controle: analógico, A quack, Start pausa).

## Fluxo de trabalho
Antes de cada `git push`, resuma as mudanças e peça confirmação.

## Pastas
`index.html` fica na raiz (navegador e GitHub Pages). `desktop/main.js` (Electron), `ferramentas/servidor.js` (rede local), `ferramentas/gen_bg.py` (gera os fundos em `ferramentas/fundos/`), `docs/TODO.md`. Os `.bat` ficam na raiz para duplo clique.

## Desktop
`desktop/main.js` e `package.json` empacotam o `index.html` com Electron (`npm start`, `npm run dist:portable`, `npm run dist:win`). `ferramentas/servidor.js` (`npm run servir`) serve o jogo na rede local. O jogo não depende do Electron e continua rodando direto no navegador. Não adicionar dependências de runtime.
