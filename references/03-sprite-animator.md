# Fase 3 - Props, Efeitos e Personagens Animados

Objetivo: produzir spritesheets coerentes e sem drift usando grade magenta para props/VFX e Design Sheet + Pose Guide em codigo para personagens.

## Fluxo A - Props e Efeitos (Grade Magenta)

1. **Gere 1 asset base finalizado** enviando a Style Key como referencia (sobre fundo magenta `#FF00FF`, ou `#00FF00` se o objeto tiver tons rosa/magenta).

2. **Monte a grade de entrada em Python (Pillow):**
   - Crie um canvas uniforme (ex.: 1x6, 2x4 ou 2x5 celulas identicas com margem interna/padding) preenchido com `#FF00FF`.
   - Cole o asset finalizado centralizado em todas as celulas (travando escala, proporcao e ponto de pivo).

3. **Edite todos os frames em 1 unica chamada no `image_gen`:**
   - Envie a grade magenta + a Style Key.
   - Descreva cada frame em uma frase numerada (ex.: Frame 1: estado inicial; Frame 2: rachadura luminosa surge; ... Frame N: particulas assentam no chao).
   - Exija preservacao do fundo magenta puro e do alinhamento de cada celula.

4. **Fatie e limpe:**
   - Rode `scripts/pixel_snap.py snap --chroma-key` com `palette.json` e depois `scripts/pixel_snap.py slice` para exportar os frames alinhados.

## Fluxo B - Personagens (Design Sheet + Pose Guide)

1. **Aprove o Design Sheet (turnaround) primeiro:**
   - Envie a Style Key para `image_gen` pedindo uma folha de personagem com 4 vistas alinhadas (frente, 3/4 isometrico, perfil, costas) sobre fundo neutro.
   - Nao anime nenhum movimento antes de aprovar este sheet.

2. **Defina o escopo de MVP:**
   - Comece apenas com `idle` (4 frames) e `walk` (6 ou 8 frames) em 4 direcoes (ou 2 direcoes diagonais frente-dir e costas-dir + espelhamento horizontal na engine).

3. **Gere o Pose Guide em codigo (Python/Pillow):**
   - Desenhe uma tira horizontal de celulas iguais sobre fundo magenta `#FF00FF`.
   - Em cada celula, desenhe um rascunho geometrico simples (blocos coloridos distintos para cabeca, tronco, capa, perna esquerda, perna direita e arma) marcando exatamente a silhueta e a passada daquele frame.

4. **Pinte o personagem sobre o Pose Guide no `image_gen`:**
   - Envie o **Pose Guide** + o **Design Sheet** aprovado + a **Style Key**.
   - Instrua o modelo a pintar o personagem exatamente sobre a silhueta de cada pose, mantendo fielmente roupas, arma, cores e proporcoes do Design Sheet, preservando o fundo magenta puro.

5. **Pos-processe e valide o ciclo:**
   - Rode `scripts/pixel_snap.py snap --chroma-key` com `palette.json`.
   - Fatie com `scripts/pixel_snap.py slice` alinhando o pivo na base central entre os pes.
   - Gere um GIF de teste (ou preview em loop) para confirmar ausencia de tremor (drift) e fechamento suave do ciclo.

## Criterio de Conclusao

- Spritesheets fatiados ou em tira horizontal com fundo transparente puro (alfa 0/255), paleta unificada e pivo alinhado na base.
