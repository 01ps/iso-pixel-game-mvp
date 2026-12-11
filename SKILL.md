---
name: iso-pixel-game-mvp
description: Guia passo a passo para criar um MVP de jogo isometrico em pixel art HD-2D com iluminacao dinamica usando Nano Banana. Use quando o usuario quiser construir ou avancar qualquer etapa do jogo isometrico: definir camera e Style Key, fazer Pixel Snap e paleta unificada, pintar mapas sem emendas com Color Plan e bordas coladas, animar props em grade magenta ou personagens com Design Sheet e Pose Guide, gerar Normal Maps ou montar o MVP jogavel 640x360 em WebGL/Godot.
allowed-tools: image_gen
---
# iso-pixel-game-mvp

Pipeline completo e modular para construir um MVP de jogo isometrico em pixel art HD-2D (estilo Starglade) usando Nano Banana, um passo de cada vez, preservando consistencia absoluta de camera, escala, paleta e iluminacao entre todas as fases.

## When to Use

- Ao iniciar um novo MVP de jogo isometrico 2D com visual pixel art de alta densidade e luz dinamica.
- Quando o usuario pedir para executar a proxima etapa do jogo (Style Key, Pixel Snap, Mapa, Sprites/Animacoes, Normal Maps ou codigo do MVP).
- Sempre que for necessario manter coerencia visual entre assets gerados por IA em sessoes diferentes.

## Regras Globais (Validas em Todas as Fases)

Estas invariantes garantem que todos os assets se encaixem no mesmo jogo:

- **Camera:** Projecao isometrica ortografica 2D (~30 graus, grade de losango 2:1 no chao, sem distorcao de perspectiva).
- **Resolucao interna:** Canvas pixel-perfect de `640x360` (16:9), sempre pintado em alta resolucao (ex.: `2720x1530`) e reduzido via `scripts/pixel_snap.py` para 1 cor por celula de pixel.
- **Referencia mestra:** A imagem **Style Key** aprovada na Fase 1 deve acompanhar praticamente toda chamada ao `image_gen`.
- **Paleta unica:** Todo asset de cor (mapa, props, personagens) deve ser quantizado para o arquivo `palette.json` extraido da Style Key. Excecao obrigatoria: **Normal Maps nunca sao quantizados para a paleta do jogo**.
- **Um passo por vez:** Identifique em qual fase o usuario esta, leia apenas o arquivo de referencia correspondente na tabela abaixo e conclua a validacao daquela fase antes de sugerir a proxima.

## Roteiro por Fases

| Fase | Objetivo | Recurso da Skill |
| --- | --- | --- |
| **Fase 1 - Style Key e Paleta** | Definir Biblia de Estilo, gerar Style Key no Nano Banana e extrair `palette.json` | `references/01-style-key.md` + `scripts/pixel_snap.py` |
| **Fase 2 - Mapa Sem Emendas** | Desenhar Color Plan, dividir em blocos e pintar colando faixas vizinhas | `references/02-map-builder.md` + `scripts/pixel_snap.py` |
| **Fase 3 - Props e Personagens** | Animar props/VFX em grade magenta e personagens com Design Sheet + Pose Guide | `references/03-sprite-animator.md` + `scripts/pixel_snap.py` |
| **Fase 4 - Normal Maps e MVP** | Gerar Normal Maps e montar o MVP jogavel 640x360 com Y-sorting e luz 2D | `references/04-normal-lighting-mvp.md` |

## Steps

1. Pergunte ou identifique em qual fase o usuario quer trabalhar agora (se for o inicio do projeto, comece direto pela Fase 1).

2. Leia o arquivo correspondente em `references/` antes de gerar imagens ou codigo para aquela fase.

3. Execute a fase produzindo os arquivos reais no workspace e validando os criterios de qualidade descritos na referencia.

4. Ao concluir a fase atual, mostre o resultado ao usuario e proponha avancar para a proxima fase da tabela.

## Gotchas

- Nao tente gerar todas as fases de uma vez: cada etapa depende da aprovacao visual da anterior (a paleta depende da Style Key; os blocos do mapa dependem dos vizinhos; as animacoes dependem do Design Sheet).
- Nunca use redimensionamento suave (bilinear/lanczos) como etapa final de pixel art: use sempre `scripts/pixel_snap.py` para manter pixels quadrados sem mixels.
- Nunca aplique quantizacao de paleta em Normal Maps, pois eles armazenam vetores de direcao de superficie em RGB.
