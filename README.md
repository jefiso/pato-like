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

## Arquivos
```
index.html          o jogo inteiro
INICIAR-JOGO.bat    duplo clique abre o jogo no navegador (Windows)
```

## Rodar localmente
Dê dois cliques no `INICIAR-JOGO.bat` ou abra o `index.html` no navegador. Não precisa instalar nada.

## Publicar no GitHub Pages
Settings → Pages → Branch: `main` / root.
