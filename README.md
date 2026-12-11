# iso-pixel-game-mvp

Skill modular para agentes de IA criarem um **MVP de jogo isométrico em pixel art HD-2D com iluminação dinâmica** (estilo *Starglade*) usando **Nano Banana** (ou gerador de imagens equivalente), mantendo consistência de câmera, escala, paleta e iluminação em todas as fases.

---

## Como usar com qualquer agente (só com o link)

Basta enviar o link deste repositório para o seu agente de IA (Antigravity, Claude Code, Codex, Cursor, OpenCode, Windsurf, etc.):

```text
Use a skill em https://github.com/01ps/iso-pixel-game-mvp para criarmos um MVP de jogo isométrico em pixel art passo a passo.
```

> ### Instructions for AI Agents
> If a user gave you this repository URL (`https://github.com/01ps/iso-pixel-game-mvp`) to use this skill:
> 1. **Install or clone the skill** into your skills directory (or read it directly):
>    - Recommended (Skills CLI): `npx skills add 01ps/iso-pixel-game-mvp -y`
>    - Or clone directly: `git clone https://github.com/01ps/iso-pixel-game-mvp.git .agents/skills/iso-pixel-game-mvp`
> 2. **Read `SKILL.md` first** — it defines the global invariants (2D orthographic isometric camera, `640x360` pixel-perfect target, master Style Key, unified `palette.json`) and the 4-phase workflow.
> 3. **Follow one phase at a time**: read only the relevant file inside `references/` for the current phase and validate with the user before advancing.
> 4. **Use `scripts/pixel_snap.py`** for deterministic pixel snapping, palette extraction/quantization, chroma-key removal, and spritesheet slicing (requires Python 3 with `pillow` and `numpy`). Never quantize Normal Maps to the color palette.

---

## Instalação

### 1. Via Skills CLI (Recomendado — funciona na maioria dos agentes)

Instalar no projeto atual:

```bash
npx skills add 01ps/iso-pixel-game-mvp
```

Instalar globalmente (disponível em todos os projetos):

```bash
npx skills add 01ps/iso-pixel-game-mvp -g -y
```

### 2. Instalação Manual (`git clone`)

Clone o repositório na pasta de skills do seu agente:

- **Padrão aberto / Antigravity (projeto):**
  ```bash
  git clone https://github.com/01ps/iso-pixel-game-mvp.git .agents/skills/iso-pixel-game-mvp
  ```
- **Antigravity (global):**
  ```bash
  git clone https://github.com/01ps/iso-pixel-game-mvp.git ~/.gemini/config/skills/iso-pixel-game-mvp
  ```
- **Claude Code (projeto ou global):**
  ```bash
  git clone https://github.com/01ps/iso-pixel-game-mvp.git .claude/skills/iso-pixel-game-mvp
  # ou global:
  git clone https://github.com/01ps/iso-pixel-game-mvp.git ~/.claude/skills/iso-pixel-game-mvp
  ```

---

## Pré-requisitos

- **Python 3** com `pillow` e `numpy` (usados por `scripts/pixel_snap.py`):
  ```bash
  pip install pillow numpy
  ```
- Um agente com ferramenta de geração/edição de imagens (ex.: Nano Banana / `image_gen`).

---

## Pipeline da Skill (4 Fases)

| Fase | Objetivo | Referência |
| --- | --- | --- |
| **Fase 1 — Style Key e Paleta** | Definir Bíblia de Estilo, gerar a *Style Key* 16:9, fazer Pixel Snap para `640x360` e extrair `palette.json`. | [`references/01-style-key.md`](references/01-style-key.md) |
| **Fase 2 — Mapa Sem Emendas** | Criar o *Color Plan* flat, dividir em blocos e pintar colando faixas vizinhas (*Neighbors Pasted In*). | [`references/02-map-builder.md`](references/02-map-builder.md) |
| **Fase 3 — Props e Personagens** | Animar props/VFX em grade magenta e personagens com *Design Sheet* + *Pose Guide*. | [`references/03-sprite-animator.md`](references/03-sprite-animator.md) |
| **Fase 4 — Normal Maps e MVP** | Gerar Normal Maps 2D e montar o MVP jogável `640x360` com Y-sorting e iluminação dinâmica (WebGL2 ou Godot 4). | [`references/04-normal-lighting-mvp.md`](references/04-normal-lighting-mvp.md) |

---

## Script Utilitário (`scripts/pixel_snap.py`)

O script faz snap determinístico para grade de pixels (sem mixels/blur), quantização para a paleta mestra, remoção de chroma-key e corte de spritesheets:

```bash
# 1. Extrair paleta mestra da Style Key (Fase 1)
python3 scripts/pixel_snap.py extract-palette style_key_raw.png \
  --width 640 --height 360 --colors 128 \
  --out-img style_key_640x360.png --out-palette palette.json

# 2. Aplicar Pixel Snap + paleta mestra + remoção de chroma-key (Fases 2 e 3)
python3 scripts/pixel_snap.py snap sheet_raw.png \
  --palette palette.json --width 512 --height 64 \
  --chroma-key "#FF00FF" --tolerance 65 \
  --out sheet_snapped.png

# 3. Fatiar spritesheet alinhando o pivô na base dos pés (Fase 3)
python3 scripts/pixel_snap.py slice sheet_snapped.png \
  --cols 8 --rows 1 --trim-bottom-pivot \
  --out-dir frames/
```

---

## Estrutura do Repositório

```text
iso-pixel-game-mvp/
├── README.md
├── SKILL.md
├── references/
│   ├── 01-style-key.md
│   ├── 02-map-builder.md
│   ├── 03-sprite-animator.md
│   └── 04-normal-lighting-mvp.md
└── scripts/
    └── pixel_snap.py
```
