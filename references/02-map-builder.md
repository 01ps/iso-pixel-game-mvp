# Fase 2 - Mapa Isometrico Sem Emendas (Color Plan + Vizinhos Colados)

Objetivo: criar o cenario jogavel do MVP como uma pintura continua sem aspecto repetitivo de tiles, usando um rascunho flat de cores (Color Plan) e costura de vizinhos nas bordas.

## Passo a Passo

1. **Crie o Color Plan (mapa flat por cores):**
   - Defina uma legenda simples de 5 a 15 cores chapadas onde cada cor representa um material (ex.: cinza `#7A7A7A` = estrada de pedra, ciano `#00B4D8` = agua, marrom `#5C4033` = parede/barranco, verde `#2D6A4F` = vegetacao).
   - Para um MVP enxuto, desenhe o Color Plan em Python (Pillow) com tamanho total de **2x2** ou **3x2** blocos (cada bloco de `480x270` pixels logicos, ou `640x360` se preferir blocos de tela cheia).

2. **Divida o Color Plan em blocos sequenciais** (linha por linha, da esquerda para a direita).

3. **Pinte o Bloco 1 (bloco inicial) via `image_gen`:**
   - Envie a **Style Key** aprovada + a imagem do Bloco 1 do Color Plan.
   - Instrua o modelo a seguir rigorosamente os contornos de cada cor do Color Plan conforme a legenda de materiais, mantendo o estilo, a camera isometrica e a iluminacao da Style Key.
   - Deixe o chao limpo de objetos altos onde o personagem precisa passar por tras (esses props entrarao na Fase 3 com Y-sorting).

4. **Pinte os blocos seguintes com Vizinhos Colados (Neighbors Pasted In):**
   - Antes de chamar `image_gen`, use um script Python para compor a imagem de entrada: coloque o novo bloco do Color Plan e **cole uma faixa de 15% a 20%** dos blocos vizinhos ja finalizados nas bordas correspondentes (esquerda e/ou topo).
   - Envie essa imagem composta + a Style Key para `image_gen`, instruindo a manter intactas as faixas ja finalizadas nas bordas e pintar apenas a area flat do Color Plan, continuando rachaduras, pedras, margens de agua e sombras atraves das juntas.

5. **Costure o mapa final e aplique Pixel Snap:**
   - Una todos os blocos em uma unica imagem continua (recortando as faixas de sobreposicao).
   - Rode `scripts/pixel_snap.py snap` usando o `palette.json` da Fase 1 para garantir mesma densidade de pixel e mesma paleta da Style Key.

6. **Audite as juntas:**
   - Inspecione as linhas entre blocos em zoom 200%. Se houver degrau de cor ou desalinhamento, regenere apenas o bloco problematico com as bordas vizinhas coladas.

## Criterio de Conclusao

- Mapa completo salvo em PNG pixel-perfect com a paleta mestra.
- Mascara de colisao derivada diretamente das cores de parede/obstaculo do Color Plan.
