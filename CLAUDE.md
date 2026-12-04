# Contexto do projeto: Rougue Pato

Roguelike de navegador com um pato pixelado. Arquivo único: `index.html` (HTML + CSS + JavaScript puro, canvas 2D, sem dependências).

## Regras do projeto
- Manter tudo em um único `index.html`, sem bibliotecas externas.
- Resolução lógica 320x180; o canvas é escalado para a resolução real da tela (sprites pixelados, texto nítido). Posições são arredondadas para o pixel real com `sp()` (movimento suave). Os fundos dos mapas são pixel art na mesma escala do pato, desenhados em `drawBG` com as cores de `BIOMES[].pal` e `.bd`; pontes/aberturas só aparecem nos lados com porta (`drawDoors`). Inimigos usam `sprO` (contorno) com dois quadros em `fr`; os chefões têm ciclo de 7 quadros em `fr` (já com contorno, cor `O` da `PAL`, feitos com `spr`) e a animação percorre `fr.length`. `ferramentas/gen_bg.py` é o gerador antigo de fundos em alta resolução e não é mais usado pelo jogo.
- Loop com passo fixo de 60 Hz (`update(dt)` e `render()` separados).
- Sprites são definidos como texto (função `spr`) e a paleta fica em `PAL`.
- Dados extensíveis em tabelas: `ENEMIES` (inimigos), `BIOMES` (mapas a cada 10 salas e seus chefões), `WEAPONS` (armas do pato), `BOSSES` (ordem dos chefes), `UPS` (upgrades da run), `PERM` (upgrades permanentes do Ninho, pagos com penas), `BAKERY` (Padaria, paga com pães dos chefões), `SFX` (sons sintetizados), `MUS` (trilhas: tela inicial, uma por mapa, loja, baú e chefe; geradas frase a frase em `genPhrase`).
- Curva de dificuldade concentrada na seção DIFICULDADE (`hpMul`, `enemyCount`, `spdMul`, `fireMul`, `shotMul`, `eliteChance`, `pickEnemy`; moedas em `COINMUL`). Vida máxima limitada por `MAXHP` (8). O pato só atira em inimigos dentro de `P.range` e com linha de visão (`sees`).
- Entradas (teclado, toque, controle) viram ações em `press()`: up/down/left/right/ok/back/pause/mute/n1-n3.
- localStorage só com duas chaves, sempre dentro de try/catch: `pato_best` (recorde) e `pato_save` (penas, pães, upgrades do Ninho e da Padaria, e opções).
- Textos do jogo em português do Brasil.
- Cuidar do desempenho: evitar criar objetos pesados dentro do loop e manter o limite de partículas.

## Como testar
Abrir `index.html` no navegador (teclado: WASD/setas, Espaço quack, P/Esc pausa, M som; touch: arrastar, botão do pato para o quack, tocar no topo pausa; controle: analógico, A quack, Start pausa).

## Fluxo de trabalho
Antes de cada `git push`, resuma as mudanças e peça confirmação.

## Pastas
`index.html` fica na raiz (navegador e GitHub Pages). `desktop/main.js` (Electron), `ferramentas/servidor.js` (rede local), `ferramentas/gen_bg.py` (gerador antigo de fundos, não usado), `docs/TODO.md`. Os `.bat` ficam na raiz para duplo clique.

## Desktop
`desktop/main.js` e `package.json` empacotam o `index.html` com Electron (`npm start`, `npm run dist:portable`, `npm run dist:win`). `ferramentas/servidor.js` (`npm run servir`) serve o jogo na rede local. O jogo não depende do Electron e continua rodando direto no navegador. Não adicionar dependências de runtime.
