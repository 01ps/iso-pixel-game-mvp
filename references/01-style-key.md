# Fase 1 - Direcao de Arte, Style Key e Paleta Mestra

Objetivo: travar a camera isometrica, o estilo visual e extrair a paleta unica (`palette.json`) que governara todo o jogo.

## Passo a Passo

1. **Alinhe o tema minimo do MVP:**
   - Tema e ambientacao (ex.: ruinas na selva ao crepusculo, estacao espacial, vila medieval noturna).
   - 1 personagem focal e 1 estrutura de cenario para travar escala relativa.
   - Se o usuario deixar aberto, escolha um tema coeso e siga direto.

2. **Defina a Biblia de Estilo (resumo de 5 linhas):**
   - Camera: 2D isometrica ortografica (~30 graus, grade 2:1, sem ponto de fuga).
   - Resolucao: pintura em alta resolucao (16:9) para snap em `640x360`.
   - Luz principal: direcao unica fixa (ex.: superior esquerda) e atmosfera base.
   - Paleta alvo: 5 a 7 cores base + 2 cores emissivas de destaque (limite final entre 64 e 201 cores).
   - Acabamento: pixel art HD-2D nitida, zero UI, zero texto.

3. **Gere a Style Key com `image_gen` (aspect_ratio `16:9`):**
   - Inclua na mesma composicao: um trecho de caminho/chao isometrico, bordas de vegetacao ou muros, 1 estrutura arquitetonica e 1 personagem no centro.
   - Sem o personagem na Style Key, os assets futuros perdem referencia de escala.

4. **Valide visualmente com o usuario:**
   - Angulo isometrico coerente em todos os objetos.
   - Personagem bem legivel contra o chao.
   - Sem textos, HUD ou distorcao de perspectiva.

5. **Faca o Pixel Snap e extraia a paleta mestra:**
   - Execute `scripts/pixel_snap.py extract-palette` sobre a Style Key aprovada para gerar `style_key_640x360.png` e `palette.json`.
   - Mostre uma previa ampliada em nearest-neighbor (3x ou 4x) para confirmar que os pixels ficaram limpos e sem mixels.

## Criterio de Conclusao

- Style Key aprovada salva em disco.
- `palette.json` gerado e validado (entre 64 e 201 cores).
