# Contexto do projeto: Rougue Pato

Roguelike de navegador com um pato pixelado. Arquivo único: `index.html` (HTML + CSS + JavaScript puro, canvas 2D, sem dependências).

## Regras do projeto
- Manter tudo em um único `index.html`, sem bibliotecas externas.
- Resolução lógica 320x180; o canvas é escalado para a resolução real da tela (sprites pixelados, texto nítido).
- Loop com passo fixo de 60 Hz (`update(dt)` e `render()` separados).
- Sprites são definidos como texto (função `spr`) e a paleta fica em `PAL`.
- Dados extensíveis em tabelas: `ENEMIES` (inimigos), `UPS` (upgrades), `SFX` (sons sintetizados).
- Não usar localStorage além do recorde (`pato_best`), sempre dentro de try/catch.
- Textos do jogo em português do Brasil.
- Cuidar do desempenho: evitar criar objetos pesados dentro do loop e manter o limite de partículas.

## Como testar
Abrir `index.html` no navegador (teclado: WASD/setas, Espaço quack, P pausa, M som; touch: arrastar, botão do pato para o quack).

## Fluxo de trabalho
Antes de cada `git push`, resuma as mudanças e peça confirmação.
