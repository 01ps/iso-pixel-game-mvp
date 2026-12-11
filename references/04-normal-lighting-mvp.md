# Fase 4 - Normal Maps, Iluminacao Dinamica 2D e MVP Jogavel

Objetivo: adicionar profundidade e luz dinamica em tempo real aos assets 2D usando Normal Maps gerados no Nano Banana e montar o MVP jogavel em `640x360`.

## Passo a Passo

1. **Gere os Normal Maps no `image_gen`:**
   - Envie o mapa final de cor (e os props principais) como entrada para `image_gen`.
   - Peca um **tangent-space normal map** alinhado pixel a pixel com a imagem original: fundo plano em `#8080FF`, faces inclinadas para a direita mais avermelhadas, para cima mais esverdeadas, sem sombras pintadas, sem texto e sem alterar a geometria.
   - Redimensione o Normal Map para as mesmas dimensoes exatas da textura de cor usando escala limpa, **sem nunca quantizar para a paleta do jogo** (os canais RGB representam vetores XYZ).

2. **Escolha a engine do MVP:**
   - **Padrao recomendado (mais rapido para testar):** HTML5 + WebGL2 em projeto leve (roda direto no navegador).
   - **Alternativa nativa:** Godot 4 usando `CanvasTexture` (Diffuse + Normal Map) e nos `PointLight2D`.

3. **Configure a camera e o render pixel-perfect:**
   - Framebuffer interno fixo em `640x360` com filtragem `NEAREST` (sem suavizacao) escalado para a tela preservando 16:9.
   - Camera 2D isometrica acompanhando o personagem com coordenadas arredondadas para inteiros (`Math.round`) no momento do desenho para evitar tremulacao sub-pixel.

4. **Implemente o fragment shader de luz 2D com Normal Map:**
   - Amostre `albedo` (textura de cor) e `normal` (`texture(uNormal, uv).rgb * 2.0 - 1.0`).
   - Some uma luz ambiente baixa (ex.: tom azulado para cena noturna/crepusculo) com a contribuicao difusa de luzes pontuais dinamicas (`max(dot(N, L), 0.0) * attenuation * lightColor`).
   - Se a luz parecer vir do lado vertical oposto, inverta `normal.y = -normal.y` (convencao OpenGL vs DirectX).
   - Inclua pelo menos 2 luzes de teste no MVP: 1 luz fixa em um elemento emissivo (cristal/tocha) e 1 luz movel seguindo o personagem ou o cursor/projetil.

5. **Implemente o loop jogavel minimo:**
   - Movimentacao do personagem no plano isometrico (WASD ou clique) trocando animacao (`idle` / `walk`) e direcao automaticamente.
   - **Y-sorting:** ordene todos os props e personagens pela coordenada Y da base (pe) a cada frame.
   - Colisao basica lida a partir do Color Plan da Fase 2 (ou retangulos simples).

## Criterio de Conclusao

- MVP rodando a 60 FPS em `640x360` pixel-perfect com pixels nitidos ao redimensionar.
- Personagem caminhando com Y-sorting correto atras e na frente de props.
- Luz movel iluminando em tempo real o relevo das pedras e estruturas via Normal Map.
