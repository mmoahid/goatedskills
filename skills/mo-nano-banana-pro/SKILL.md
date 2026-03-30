---
name: mo-nano-banana-pro
description: >
  Mo's personal master skill for generating, editing, and iterating on high-quality images
  using Google's Nano Banana (Gemini 2.5 Flash) and Nano Banana Pro (Gemini 3 Pro Preview).
  Amalgamates the official Gemini API docs, the full Nano Banana Colab cookbook, and Mo's
  private prompt-engineering analysis document. Activated when Mo asks to generate, create,
  draw, design, or edit any image, or mentions Nano Banana / Imagen / image generation.
related_skills: [nano-banana-pro, image-enhancer, screenshot-to-code]
---

# 🍌 Mo-Nano Banana Pro — Master Image Generation Skill

> **Mo's canonical playbook.** Synthesized from three sources:
> (1) Google Gemini API official docs + Gemini 3 section,
> (2) Nano Banana Colab cookbook examples,
> (3) Mo's private prompt-engineering analysis ("The Semantics of Synthesis").
>
> Plain English first. Deep technical detail underneath.
> Always explain what you're doing and why, in terms Mo can verify and approve.

---

## What This Is (Feynman Version)

Think of Nano Banana as a world-class art director with a photographic memory
of every image ever made. You brief it like you'd brief a creative director —
not a list of keywords, but a clear story: who's in it, where, what's happening,
what mood, what camera, what style.

- **Nano Banana (Flash)** = fast, affordable, good enough for 95% of use cases.
- **Nano Banana Pro (Gemini 3)** = slower, smarter, best for complex layouts,
  infographics, text-in-image, and multi-step creative reasoning.

**The single biggest mistake people make:** treating this like a search engine
("cat, banana, restaurant"). It understands English sentences. Write sentences.

---

## Table of Contents

1. [The Two Models: Which to Use When](#the-two-models)
2. [The Thinking Process (Nano Banana Pro Secret Weapon)](#the-thinking-process)
3. [Core Prompting Principles](#core-prompting-principles)
4. [The Subject-Context-Modifier Triad](#the-subject-context-modifier-triad)
5. [Aspect Ratio Engineering](#aspect-ratio-engineering)
6. [Case Studies: Mo's Exact Examples Decoded](#case-studies)
7. [Text in Images](#text-in-images)
8. [Multi-Turn Iterative Refinement](#multi-turn-iterative-refinement)
9. [Safety Parameters](#safety-parameters)
10. [Photography Vocabulary Cheatsheet](#photography-vocabulary-cheatsheet)
11. [Prompt Templates by Use Case](#prompt-templates-by-use-case)
12. [Logo & App Icon Mastery](#logo--app-icon-mastery)
13. [Common Failures & Surgical Fixes](#common-failures--fixes)
14. [Quality Checklist](#quality-checklist)
15. [Script Reference](#script-reference)

---

## The Two Models

| | Nano Banana (Flash) | Nano Banana Pro (Gemini 3) |
|---|---|---|
| **Speed** | Fast | Slower (worth it) |
| **Cost** | Lower | Higher |
| **Best for** | Quick drafts, social posts, product shots | Infographics, complex layouts, text-in-image, spatial reasoning |
| **Key superpower** | Speed + volume | "Thinking process" before generating |
| **Text rendering** | Basic | High-fidelity (use PNG not JPEG) |
| **Complex instructions** | Good | Excellent |

**Rule:** Use Flash for exploration. Use Pro for finals when you need precision.

---

## The Thinking Process

**What it is (plain English):**
Nano Banana Pro doesn't just start drawing. It first *thinks* — like a creative
director sketching on a whiteboard before touching a canvas. It plans the
composition, resolves logical contradictions in your prompt, and maps abstract
concepts to visual elements.

**What this means for how you prompt:**
You can give it complex, layered instructions and it will figure out the *how*.
Example: "make a photosynthesis infographic designed like a recipe card for kids"
— it maps sunlight → ingredient 1, water → ingredient 2, sugar → finished dish,
then builds the layout.

**How to leverage it:**
Use "Chain-of-Visual-Thought" prompting — describe the *logic* of the image, not
just the end result. Tell it how to organize the visual structure:
> "Show the inputs on the left side, connected by arrows to the process in the center,
> with the output prominently on the right. Label each section clearly."

This dramatically improves "Prompt Adherence" (how closely the output matches intent).

---

## Core Prompting Principles

### 1. Sentences, Not Keywords

❌ **Bad:** `fancy restaurant, nano banana, Gemini theme, bokeh, 4k`

✅ **Good:** *"A single nano banana dish plated with molecular gastronomy precision
on a slate-grey stone plate, placed on the white tablecloth of a dimly-lit Michelin-star
restaurant. Warm tungsten candlelight catches the metallic, bioluminescent texture of
the banana. Deep blue and purple Gemini-constellation light patterns are subtly
reflected in the crystal wine glass beside the dish. Macro photography, f/1.8,
shallow depth of field, bokeh background. 1:1 square."*

The model understands grammar, verbs, relationships, and intent — not tag clouds.

### 2. The Context-Dominance Principle

Your environment setting usually overrides everything else. "Restaurant" as a context
forces the model toward: tablecloths, silverware, warm lighting, bokeh background,
shallow depth-of-field. "Nano" in that context manifests as molecular gastronomy
precision or bioluminescence — not a circuit board.

Use environment context intentionally to control the overall aesthetic direction.

### 3. Describe What You Want (Not What You Don't)

❌ `no blur on text, not dark, no distortion`
✅ `razor-sharp text, bright airy lighting, clean geometric precision`

Negative phrasing reinforces the concept. Reframe as positive instructions.

### 4. Explain Purpose and Placement

Always tell the model where the image will be used:
> "This is a hero image for a website. Keep the main subject in the right third
> of the frame — the left 40% will have text overlaid on it."

### 5. Specify Format at the End

Always close every prompt with the aspect ratio:
`1:1 square` / `16:9 landscape` / `9:16 portrait` / `4:3` / `3:4`

---

## The Subject-Context-Modifier Triad

Every successful Nano Banana prompt follows this pattern:

```
[SUBJECT] + [CONTEXT/ENVIRONMENT] + [STYLE MODIFIERS]
```

| Element | What it controls | Example |
|---|---|---|
| **Subject** | What's in focus | "A nano banana dish" |
| **Context** | Environment, action, time of day | "in a Michelin-star restaurant at candlelit dinner service" |
| **Modifier** | Rendering style, camera, theme | "Gemini theme, macro lens f/1.8, bioluminescent, 1:1 square" |

**The Subject sets the focal point.**
**The Context sets the global lighting and atmosphere.**
**The Modifier sets the rendering pipeline.**

---

## Aspect Ratio Engineering

**Plain English:** The shape of the canvas isn't just a border — it trains the
model's attention differently. 16:9 triggers cinematic/landscape instincts.
9:16 triggers mobile-first portrait instincts. 1:1 triggers product-focused,
centered composition instincts.

| Ratio | Pixels | Best For | Compositional Bias |
|---|---|---|---|
| **1:1** | 1024×1024 | Product shots, icons, social posts | Centered, symmetrical, subject-forward |
| **16:9** | 1344×768 | Website heroes, cinematic, landscapes | Wide, narrative, environmental storytelling |
| **21:9** | 1536×672 | Ultra-cinematic, sci-fi, brand vistas | Panoramic, epic, anamorphic feel |
| **4:3** | 1184×864 | Editorial, classic photo style | Balanced, "golden ratio," timeless |
| **3:4** | 864×1184 | Magazines, posters, print | Vertical emphasis, premium print |
| **9:16** | 768×1344 | Instagram/TikTok stories, mobile | Immersive vertical, fills small screens |

**Rule:** Always state the ratio at the end of every prompt. The model defaults to
1:1 but the best choice varies dramatically by use case.

---

## Case Studies

### Case Study A: "The Nano Banana Dish in a Fancy Restaurant with Gemini Theme"

**What the model does internally:**
1. **Object synthesis:** Combines "banana" (organic, curved, yellow-green) with "nano" (precise, metallic, possibly bioluminescent, tech-forward)
2. **Style macro activation:** "Fancy restaurant" triggers a cluster of visual defaults — white tablecloth, warm candlelight (~2700K), shallow depth of field, crystal glassware, dark ambient background
3. **Abstract theme injection:** "Gemini" → deep blue/purple gradients, sparkles, twin motifs, constellation patterns

**Optimized prompt:**
```
A single nano banana dish plated with molecular gastronomy precision on a black
slate plate. The banana itself is miniature, metallic-textured, with a subtle
bioluminescent blue-purple glow. Surrounding it: a ring of blue and purple
edible glitter and twin geometric garnishes referencing the Gemini twins.
The setting is a candlelit Michelin-star restaurant — white tablecloth,
crystal glassware with reflected constellation-like light patterns,
warm tungsten ambient at 2700K, dark background receding into bokeh.
Macro photography, 100mm, f/1.8, ultra-shallow depth of field.
1:1 square. Photorealistic.
```

### Case Study B: "My Cat Eating a Nano Banana Under the Gemini Constellation"

**What the model must resolve:**
- "My cat" + indoor restaurant setting + "Gemini constellation" visible overhead
- Contradiction: restaurants have ceilings; constellations require open sky

**Model's "Creative Resolution":** Glass ceiling, holographic projection, or
outdoor terrace. You can guide which resolution to choose:
> "The restaurant has a retractable glass ceiling, currently open to the night sky,
> where the Gemini constellation is clearly visible directly above the table."

**Multi-input note:** If you provide a photo of your actual cat, the model
preserves that cat's specific fur pattern, eye color, and markings. Without a
reference photo, it defaults to a "high-probability" cat (tabby or Persian).

### Case Study C: "Photosynthesis as a Recipe Infographic for Kids"

**The Gemini 3 "Thinking" advantage:**
It must map: Sunlight → Ingredient, Water → Ingredient, CO₂ → Ingredient,
Sugar → Finished Dish, then lay this out as a recipe card with clear text labels
in a kids' cookbook style.

**Key constraints:**
- Text labels must be under 25 characters (preferably 3-5 words)
- Specify exact spatial layout ("ingredients on the left, arrows to center, output on right")
- Use PNG output (JPEG compression blurs text edges)
- Use "illustration" or "cartoon" style if children appear (bypasses photorealism safety filter)

**Optimized prompt:**
```
A vibrant infographic styled as a page from a colorful children's cookbook.
Title at top: text "Photosynthesis Recipe". Left column: three ingredient cards —
text "Sunlight" with a sun icon, text "Water" with a water drop, text "CO2" with
a cloud. Center: a large green leaf as the "mixing bowl". Right column: the
finished dish card — text "Sugar + Oxygen" with a golden glow. Bold arrows
connect left to center to right. Flat illustration style, Pantone-bright colors,
rounded corners, friendly and educational. 16:9 landscape. PNG format.
```

---

## Text in Images

**Plain English:** Nano Banana Pro can render legible text — but it requires
very specific instructions. Think of it like briefing a sign painter, not a
search engine.

### Rules for Text-in-Image

1. **Keep text under 5 words per element** — complex sentences always fail
2. **Use the format:** `text "YOUR WORDS HERE"` inside the prompt
3. **Repeat the exact text twice** — once in the spec, once as a final reminder
4. **Always use PNG** — JPEG compression blurs letter edges
5. **High contrast** — specify text color vs background with strong contrast
6. **Spatial anchoring** — tell it exactly where the text appears

### Template

```
The image contains:
- HEADLINE: text "YOUR HEADLINE" — [Bold geometric sans-serif], large,
  centered at top, color [HEX], against [HEX] background
- SUBTEXT: text "SHORT LINE" — [Regular weight], half the headline size,
  directly below, color [HEX]

Final verification: the headline reads exactly "YOUR HEADLINE" with no
spelling errors or character distortion. Pixel-perfect text rendering.
```

---

## Multi-Turn Iterative Refinement

**Plain English:** This isn't "fire and forget." It's a conversation.
Generate a draft, look at it, give one or two surgical notes, iterate.
Never throw away a nearly-good image — refine it.

### The Three-Phase Workflow

**Phase 1 — Draft (fast):**
Generate 2–3 quick variations. Don't obsess over details. Pick the best concept.

**Phase 2 — Iterate (surgical):**
Write what to keep AND what to change specifically:
```
Keep everything from the previous image: composition, lighting, background, style.
Change ONLY these things:
1. The banana should be slightly more metallic and less organic-looking
2. Add one additional sparkle reflection in the wine glass
3. Shift the background from warm amber to a cooler blue-purple
Do not change anything else.
```

**Phase 3 — Final:**
Render at highest needed resolution with the locked prompt.

### Iteration Patterns

| Pattern | Use For | Prompt Structure |
|---|---|---|
| **Surgical Swap** | Change one element only | "Replace only [X] with [Y]. Keep everything else identical." |
| **Style Transfer** | Same content, different look | "Re-render in [style]. Preserve exact composition and layout." |
| **Mood Shift** | Change atmosphere | "Keep all content. Shift mood from [X] to [Y]. Adjust: color temp, contrast, lighting." |
| **Outpainting** | Extend the canvas | "Extend [direction] by [X]%. Seamlessly continue the scene matching existing style." |
| **Color Grade** | Apply film/tone treatment | "Apply [grade name] color treatment. Keep all subjects and composition unchanged." |

---

## Safety Parameters

**Plain English:** There are built-in guardrails. Knowing them helps you
work with them instead of hitting invisible walls.

| Parameter | Default | What It Means |
|---|---|---|
| `person_generation` | `allow_adult` | Adults OK, children in photorealistic style often blocked |
| Safety filters | Medium | Dramatic/violent content may trigger false positives |

**Workarounds:**
- Children or students: use `illustration`, `cartoon`, or `vector art` style — this bypasses the strict photorealism filter
- Dramatic scenes with conflict: replace "blood" with "red energy fluid", "battle" with "intense competition"
- The custom LLM should assess "edginess" of a request and suggest appropriate style adjustments

---

## Photography Vocabulary Cheatsheet

Use these exact terms. The model has deep training on photography EXIF data.

### Lens & Aperture

| Effect | Prompt Language |
|---|---|
| Blurry background (isolation) | `f/1.4 to f/2.8, shallow depth of field, sharp subject, bokeh background` |
| Everything sharp | `f/11 to f/16, deep focus, everything tack-sharp` |
| Wide environment | `24mm wide angle, small subject in large environment` |
| Intimate portrait | `85mm to 135mm portrait lens, compressed perspective` |
| Cinematic epic | `Anamorphic 2.39:1, 35mm cinema lens, slight barrel distortion` |
| Product macro | `Macro photography, 1:1 magnification, ring flash, studio white` |

### Lighting

| Type | Prompt Language |
|---|---|
| Natural window | `Soft directional window light from camera-left, overcast sky, 5600K daylight` |
| Golden hour | `Magic hour sunlight, 45° above horizon, warm 3200K, long soft shadows` |
| Studio portrait | `Three-point lighting: key softbox 45° left, fill reflector right, rim from behind` |
| Dramatic noir | `Single hard light, deep shadows, high contrast, chiaroscuro` |
| Neon night | `Cyan and magenta neon spill from storefront signs, wet reflective pavement` |
| Product catalog | `High-key studio, white seamless background, two large flanking softboxes, zero shadows` |

### Camera Position

| Position | Prompt |
|---|---|
| Eye-level | `Camera at subject's eye level, straight-on` |
| Heroic low | `Low-angle shot, camera near ground pointing up` |
| Vulnerable high | `Bird's-eye view, 45° downward` |
| Aerial | `Aerial photograph from 200m, DJI Mavic-style top-down` |
| Dutch tilt | `Camera tilted 15° clockwise, dynamic diagonal composition` |

### Film Stocks & Color Grades

| Look | Prompt |
|---|---|
| Warm nostalgic | `Kodak Portra 400 emulation — warm, slightly overexposed, lifted shadows` |
| Saturated vibrant | `Fujifilm Velvia — punchy saturation, deep blacks` |
| Cold editorial | `Kodak T-Max — cool, desaturated, high-contrast blacks` |
| Cinematic matte | `Lifted shadows (matte finish), pulled highlights, slight teal-orange grade` |

---

## Prompt Templates by Use Case

### 🍽️ Product / Hero Shot (Pureplate context)

```
A [product description — material, color, shape] photographed in [lifestyle/studio context].
Resting on [surface]. Background: [description]. Lighting: [setup from cheatsheet].
Camera angle: [top-down flatlay / 3/4 angle / straight-on]. [Props if any].
Photo-realistic, commercial quality. No brand markings. [Aspect ratio].
```

### 🖼️ Editorial / Hero Photography

```
A [age/gender/ethnicity] [profession] [action verb]-ing in [specific location].
[Key visual detail: clothing, background, mood]. Atmosphere: [emotional tone].
Shot at [focal length], [aperture], [lighting]. [Color grade]. 16:9 landscape.
[Note any text overlay safe zones].
```

### 🎨 Illustration / Digital Art

```
[Style reference] illustration of [subject] [action] in [setting].
Color palette: [3-5 hex codes or named colors].
Line weight: [hairline / medium / bold]. Texture: [flat / grain / painterly].
Inspired by [art movement or era]. [Aspect ratio].
```

### 🌄 Landscape / Nature

```
[Time of day] [weather] at [specific location type]. [Key features].
Light quality: [golden, diffused, storm, blue hour]. Camera: [position].
Mood: [describe]. No people. Photo-realistic. [Aspect ratio].
```

### 🎬 Cinematic Scene

```
Movie still from [genre] film. [Scene: location, time, action].
[Character description and action]. Cinematography: [style reference].
Anamorphic lens flares. Film grain. 21:9 ultra-wide cinematic.
```

### 📊 Infographic / Data Visual (Nano Banana Pro only)

```
[Layout type: recipe card / dashboard / timeline / comparison chart].
Title: text "[TITLE]". [Describe spatial layout: left / center / right sections].
[List each labeled element with its visual representation].
Style: [flat illustration / clean editorial / colorful children's book].
All text pixel-perfect, legible, spelled correctly. PNG format. [Aspect ratio].
```

---

## Logo & App Icon Mastery

> **The hardest thing to generate.** Always multi-turn. Never one-shot a logo.

### Fundamental Rules

1. Never name existing brands — describe their visual qualities
2. Specify exact letterform if it's a lettermark
3. Give hex codes — "blue" is useless, `#1E3A8A` is not
4. Describe negative space — it's often the magic
5. Request "vector-clean aesthetic"
6. Specify corner radius for icons (Apple HIG: 22.5% of width)
7. Describe stroke weight: "2px stroke on 100px canvas"
8. Describe small-size readability — 16px or 512px?

### Logo Prompt Template

```
A minimalist [logomark / wordmark / lettermark / combination mark] for
[company description — what it does, who it serves].

VISUAL CONCEPT: [One sentence: the core visual idea and any embedded metaphor.]

LETTERFORM (if lettermark): The letter "[X]" in [geometric sans / humanist / serif].
[Describe any specific modification to the letterform.]

COLORS: Primary: [HEX]. Secondary: [HEX or none]. Background: [HEX or transparent].

STYLE: Vector-clean. No gradients unless specified. No shadows. No texture.
No embossing. Flat geometric construction. Scalable 16px to 2000px.

NEGATIVE SPACE: [Describe any deliberate negative space shapes.]

BACKGROUND: [Pure white / transparent / brand color].

OUTPUT: 1:1 square. Logo centered.
```

### Four-Round Logo Iteration

**Round 1:** `Generate a draft logo concept. Explore visual idea only.`

**Round 2:** `Keep concept. Adjust: [1-3 specific changes only]. Bolder letterform.
Increase negative space gap. Shift [HEX] to [HEX].`

**Round 3 (if wordmark):** `Add wordmark "[NAME]" below icon. Geometric sans, all-caps,
generous letter-spacing. Width matching icon width above. Color: [HEX].`

**Round 4:** `Final render. Sharpen all vector edges. Confirm background is [HEX].
Logo perfectly centered 1:1 canvas.`

### Logo Failure Fixes

| Problem | Fix |
|---|---|
| Letters look melted | `"clean geometric letterform, not calligraphic, not distorted"` |
| Wrong letter generated | `"The capital letter 'G', Roman alphabet, no serifs"` |
| Colors drift | Repeat hex twice: `"primary blue #1E40AF (hex 1E40AF)"` |
| Gradients appear unwanted | `"strictly flat color, zero gradients, zero drop shadows"` |
| Too detailed for small sizes | `"minimum 3px stroke weight at 100px canvas size"` |
| Generic clipart feel | `"original, distinctive, not resembling stock logo libraries"` |

---

## Common Failures & Fixes

### 🐛 Subject looks generic (stock-photo feeling)
**Fix:** Add specificity — real age, ethnicity, clothing color, expression, context detail.

### 🐛 Weird hands / extra fingers
**Fix:** Either hide hands (`"composition crops at mid-torso"`) or be hyper-explicit
(`"exactly 5 fingers on each hand, correctly jointed, natural relaxed position"`).

### 🐛 Colors drifted from spec
**Fix:** State hex codes twice. Add end instruction: `"Before finalizing: confirm
primary background is [HEX]."` 

### 🐛 Text is garbled
**Fix:** Text under 5 words per element. State text twice. Add: `"Pixel-perfect
text rendering. Treat each character individually. No distortion."`

### 🐛 Edit changed too much
**Fix:** `"This is a surgical edit. Preserve 95% of the image. The ONLY change is [X].
Everything else must remain identical to the input."`

### 🐛 Image too busy / cluttered
**Fix:** `"Minimalist composition. Only [3] key elements. Everything else is
negative space. Viewer's eye goes immediately to [subject]."`

### 🐛 Composition feels flat/static
**Fix:** `"Rule of thirds: subject positioned at right-third intersection.
Leading lines draw eye toward subject from the left."`

### 🐛 Lighting is flat
**Fix:** `"Strong directional light at 45° from camera-left, slightly above eye level.
Clear highlight-shadow separation. Shadow falls lower-right. No flat frontal lighting."`

---

## Quality Checklist

**Before calling any image final, verify:**

**Composition:**
- [ ] Subject correctly positioned (rule of thirds or intentionally centered)
- [ ] Aspect ratio matches intended use
- [ ] Safe margins preserved for text overlay areas
- [ ] No distracting elements at frame edges
- [ ] Foreground / midground / background create depth

**Technical:**
- [ ] Focus sharp where intended
- [ ] Bokeh smooth and natural
- [ ] Colors match specified hex codes
- [ ] No JPEG compression artifacts (use PNG for text/logo images)
- [ ] Highlights not blown, shadows not crushed (unless intentional)

**Subject & Content:**
- [ ] Hands look natural with correct finger count
- [ ] Text legible and correctly spelled (letter by letter)
- [ ] Faces look natural and correctly proportioned
- [ ] No accidental brand marks
- [ ] Safety/cultural sensitivity check for people imagery

**Logo/Icon:**
- [ ] Correct letter, correctly proportioned
- [ ] Colors match brand hex codes exactly
- [ ] Works at 64px (zoom out to test)
- [ ] No unintended gradients, shadows, or textures
- [ ] Background correct (white / transparent / brand color)

---

## Script Reference

**Location:** `~/.openclaw/skills/nano-banana-pro/scripts/generate.sh`

```bash
bash ~/.openclaw/skills/nano-banana-pro/scripts/generate.sh [OPTIONS]

OPTIONS:
  --prompt TEXT         Image generation prompt (required)
  --filename NAME       Output filename base (default: generated)
  --resolution LEVEL    1K | 2K | 4K (default: 1K)
  --input-image PATH    Path to image for editing/iteration
  --ref-image PATH      Reference image for style matching (repeatable)
  --api-key KEY         Gemini API key (overrides env/config)
  --output-dir DIR      Output directory (default: cwd)
```

**Quick Examples:**

```bash
# Fast draft
bash generate.sh --prompt "..." --filename draft --resolution 1K

# Iterate on result
bash generate.sh --prompt "..." --input-image ./draft_1K_*.png --filename v2 --resolution 2K

# Final render
bash generate.sh --prompt "..." --input-image ./v2_*.png --filename final --resolution 4K

# With style reference
bash generate.sh --prompt "..." --ref-image ./brand_style.png --filename result --resolution 2K
```

**Output naming:** `{filename}_{resolution}_{YYYYMMDD}_{HHMMSS}.png`

---

## The Gemini Brand Aesthetic (for "Gemini Theme" requests)

When Mo or the team requests "Gemini theme," inject these specifically:

- **Colors:** Deep blue (`#4285F4`), purple, indigo gradients; Google's brand palette
- **Motifs:** Stars, sparkles, constellation patterns, twin/dual motifs (Gemini = twins)
- **Mood:** Optimistic, intelligent, clean, slightly magical
- **Lighting:** Cool blue-purple ambient with sparkle highlights
- **Patterns:** Clean geometry, connectivity lines, star maps

---

## The "Nano" Modifier Decoded

When "nano" appears in a prompt, it typically manifests as:
- Miniaturized, precise, mathematically perfect forms
- Metallic or bioluminescent texture
- High-tech plating or molecular gastronomy precision
- Silver/blue color palette associations
- Futuristic / near-future aesthetic

Context overrides this — in a restaurant context, "nano" = molecular gastronomy.
In a tech context, "nano" = circuit-level precision.

---

## UGC Product Photography — Recursive Learnings (2026-02-24)

Learned through 4 live iterations on Loma dishwasher box UGC shots:

### What actually works
- **Always use the real product photo as --ref-image.** Without it, packaging colors drift badly (e.g., white vs kraft).
- **Box texture is critical detail.** If the box is recycled kraft (#EFECE8 warm off-white) vs pure white — this single fact makes or breaks realism. Analyze the ref image first.
- **Target f/4.0, not f/2.2.** Shallow DOF (f/2.2) blurs the product text which triggers hallucination. f/4.0 keeps the whole front face sharp while still blurring the background.
- **20-25 degree horizontal rotation** is the sweet spot for UGC product angle. Front face fully visible, slight 3D depth, text naturally off-axis (readable at brand level, not hallucinated at small sizes).
- **UGC feel vs text accuracy is a real tradeoff.** You cannot maximize both simultaneously with current models. Choose your priority:
  - Max UGC feel → accept some text softness on body copy (natural in real UGC anyway)
  - Max text accuracy → looks more studio, less candid
- **9/10 UGC authenticity is achievable** with: wood counter, mug + plant background, f/4, 24mm, casual slightly-off-center framing, warm daylight.

### Text rendering rules for product shots
- Large brand name (LOMA, Cascade, etc): usually renders cleanly at slight angle
- Medium text (product category, count badges): renders 6-7/10 accuracy
- Small body copy (ingredients, claims, weight): always garbles — do not try to enforce it; instead instruct the model to show it at a natural oblique angle where imperfection is expected
- **The fix:** `"Small body copy text on the packaging should appear at the natural slight oblique angle of the box — it does not need to be pixel-perfect, as in a real UGC photo"`

### Reference image protocol
1. Get the highest quality reference image possible (official brand/Amazon)
2. Analyze it with image tool before prompting — extract exact hex colors, textures, all text verbatim
3. Pass it as --ref-image in every generation
4. In the prompt, explicitly describe the packaging using the analyzed details — do not rely on the model to infer from the ref alone
5. The combination of ref-image + detailed prompt description = best packaging accuracy

### Iteration ladder for UGC product shots
- Pass 1: --ref-image only, establish scene and composition
- Pass 2: --input-image (v1 output) + --ref-image, surgical fix: DOF, sealed box, white balance
- Pass 3 (if needed): --input-image (v2 output) + --ref-image, address remaining text/color issues
- Stop at 3 passes max — further passes rarely improve significantly

## Model Upgrade Log

- **2026-02-24:** Upgraded generate.sh from `gemini-2.0-flash-exp-image-generation` → `nano-banana-pro-preview`
  - Result: packaging accuracy 7→9, text legibility 4→8, UGC feel 7→9, lighting 8→9
  - The Flash model was incapable of accurate packaging reproduction. Nano Banana Pro handles it well.
  - Always use `nano-banana-pro-preview` for any production image generation.
  - Available image-capable models confirmed on this API key:
    - `nano-banana-pro-preview` ← USE THIS (best all-round)
    - `gemini-3-pro-image-preview` (alternative Gemini 3 image model)
    - `gemini-2.5-flash-image` (faster/cheaper, lower quality)
    - `imagen-4.0-ultra-generate-001` (Imagen 4 Ultra — uses `predict` endpoint, different API)
    - `gemini-2.0-flash-exp-image-generation` ← DO NOT USE (inferior quality)

## Sources & Lineage

This skill synthesizes:
1. **Official Gemini API docs** — image-generation, aspect ratios, safety parameters, output formats
2. **Nano Banana Colab cookbook** — prompt examples, case studies, multi-turn patterns
3. **"The Semantics of Synthesis"** — Mo's private analysis document: theoretical framework,
   aspect ratio semantics, case study forensic analysis, automation guide, system prompt design
4. **Existing nano-banana-pro SKILL.md** — scripts, templates, logo mastery, quality checklist

---

*Skill version: 2.0.0 — Mo-Nano Banana Pro Edition*
*Created: 2026-02-24 | Owner: Terodhi / Mo*
*Supersedes: nano-banana-pro v1.0.0 (for Mo's workflows)*
