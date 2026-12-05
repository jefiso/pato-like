# Rougue Pato 🦆

Roguelike de navegador com um pato pixelado. Feito em HTML + JavaScript puro (canvas), sem dependências.

## Como jogar
- Mover: WASD / setas, analógico do controle, ou arraste o dedo na tela (celular)
- O pato atira sozinho no inimigo mais próximo
- Espaço / Enter / botão A (ou o botão do pato no canto da tela): QUACK em área, que fere, empurra e apaga projéteis
- Limpe a sala e escolha 1 de 3 upgrades; depois escolha uma porta: luta, loja (moeda), tesouro (baú) ou chefe (caveira)
- Inimigos soltam moedas e corações; na loja, pise no item para comprar
- Armas: Migalha, Ovo bomba, Pena afiada, Pão duro, Bolha do lago e Pipoca (nos baús e às vezes na loja)
- Um mapa a cada 10 salas: Lago, Floresta, Pântano e Cidade, cada um com inimigos próprios
- Chefes menores nas salas 5, 15, 25 e 35 e um chefão por mapa nas salas 10, 20, 30 e 40 (Cisne Negro, Urso Pardo, Jacaré Rei e Gato Ladrão). Abaixo de metade da vida eles entram em fúria
- Cuidado com pedras (bloqueiam tiros), lagos (o pato nada; inimigos ficam lentos) e espinhos (ferem todo mundo)
- Inimigos que piscam estão prestes a atacar
- O pato só atira em quem está no alcance e à vista (pedras bloqueiam o tiro)
- Upgrades da run incluem dano em área, barreira que recarrega, vampirismo e luneta (alcance). Máximo de 8 corações
- No fim de cada run você ganha penas: gaste no **Ninho** (menu inicial) em upgrades permanentes
- Os chefões dos mapas soltam **pães**: gaste na **Padaria** (menu inicial)
- Inimigos ficam mais fortes a cada sala e às vezes aparecem em versão de elite (brilho dourado)
- P / Esc / Start: pausar (mapa e opções) | M: som on/off
- Opções: volume de efeitos e música, tremor da tela e lista de controles

## Pastas
```
index.html          o jogo inteiro (abra no navegador)
INICIAR-JOGO.bat    abre o jogo como programa (Windows)
CRIAR-EXE.bat       gera o .exe portátil em dist/
package.json        configuração do Electron e dos comandos npm
desktop/            main.js: a janela do programa (Electron)
ferramentas/        servidor.js (jogar na rede local) e gen_bg.py (gerador antigo de fundos, não usado)
docs/               TODO.md e anotações
```

## Rodar localmente
Abra o `index.html` no navegador.

## Versão desktop (Electron)
Precisa do [Node.js](https://nodejs.org) instalado. No Windows, o jeito mais fácil:
- **`INICIAR-JOGO.bat`** (duplo clique): instala o necessário na primeira vez e abre o jogo como programa.
- **`CRIAR-EXE.bat`** (duplo clique): gera um único `.exe` portátil na pasta `dist/`, pronto para mandar a amigos.

Pelo terminal:
```bash
npm install --save-dev electron electron-builder   # só na primeira vez
npm start                # abre o jogo como programa (F11 = tela cheia)
npm run dist:portable    # um único .exe portátil (dist/)
npm run dist:setup       # instalador Setup.exe (dist/)
npm run dist:win         # pasta win-unpacked (formato para enviar à Steam)
```
O `.exe` não é assinado, então o Windows pode avisar "Windows protegeu o computador". Quem for abrir clica em **Mais informações → Executar assim mesmo**. Antes de publicar, troque `author` e `appId` no `package.json`.

## Jogar com outras pessoas da mesma rede
`npm run servir` (ou `node ferramentas/servidor.js`) abre um servidor local e mostra um endereço como `http://192.168.x.x:8080`. Quem estiver no mesmo Wi-Fi abre esse endereço no navegador (inclusive no celular, com controle por toque).

## Publicar no GitHub Pages
Settings → Pages → Branch: `main` / root.
