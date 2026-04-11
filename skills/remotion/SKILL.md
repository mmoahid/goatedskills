---
name: remotion-best-practices
description: Best practices for Remotion - Video creation in React. Use when building or improving Remotion compositions, animations, scene transitions, or video generators.
metadata:
  tags: remotion, video, react, animation, composition
related_skills:
  - video-editing
  - video-downloader
  - ai-video-scroll-animation
  - react-dev
routing:
  domain_keywords:
    - remotion
    - video
    - react
    - render
    - composition
    - sequence
    - frame
    - animation
    - mp4
    - clip
    - intro
    - outro
  intent_patterns:
    - "(?:create|render|make)\\s+(?:a\\s+)?(?:video|clip|animation|intro|outro)\\s+(?:with|using|in)\\s+(?:remotion|react)"
    - "remotion|react\\s+video|programmatic\\s+video"
  lane: codex-worker
  task_type: coding-frontend
---

## When to use

Use this skill whenever you are dealing with Remotion code or building video generators with Remotion.

## Core Rules (ALWAYS apply)

### Animations
- All animations MUST be driven by `useCurrentFrame()` hook
- Write animations in seconds and multiply by `fps` from `useVideoConfig()`
- CSS transitions/animations are FORBIDDEN — they will not render correctly
- Tailwind animation class names are FORBIDDEN — they will not render correctly
- Use `interpolate()` with `extrapolateRight: "clamp"` to prevent value overshoot

### Timing & Spring Animations
- Use `spring()` for natural, physical motion — it goes from 0 to 1 over time
- Default spring config has bounce: `{ mass: 1, damping: 10, stiffness: 100 }`
- For smooth no-bounce: `{ damping: 200 }`
- For snappy UI elements: `{ damping: 20, stiffness: 200 }`
- For bouncy playful entrance: `{ damping: 8 }`
- Combine `spring()` output with `interpolate()` to map to custom ranges

```tsx
// Smooth entrance — element slides in from below
const frame = useCurrentFrame();
const { fps } = useVideoConfig();

const progress = spring({ frame, fps, config: { damping: 200 } });
const translateY = interpolate(progress, [0, 1], [60, 0]);
const opacity = interpolate(progress, [0, 1], [0, 1]);
```

### Sequencing
- Use `<Sequence from={N}>` to offset when a child starts rendering
- Use `<Series>` for sequential scenes: each child starts after the previous ends
- Children inside `<Sequence>` have their own frame counter starting at 0

### Transitions (Scene-to-Scene)
- Install: `npx remotion add @remotion/transitions`
- Use `<TransitionSeries>` + `<TransitionSeries.Transition>` for scene transitions
- Available: `fade()`, `slide()`, `wipe()`, `flip()`, `clockWipe()`
- Timing: `linearTiming({ durationInFrames: 15 })` or `springTiming({ config: { damping: 200 } })`
- Transitions SHORTEN total duration (both scenes overlap during transition)

```tsx
import { TransitionSeries, linearTiming, springTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";

<TransitionSeries>
  <TransitionSeries.Sequence durationInFrames={90}>
    <SceneA />
  </TransitionSeries.Sequence>
  <TransitionSeries.Transition
    presentation={slide({ direction: "from-left" })}
    timing={springTiming({ config: { damping: 200 }, durationInFrames: 25 })}
  />
  <TransitionSeries.Sequence durationInFrames={90}>
    <SceneB />
  </TransitionSeries.Sequence>
</TransitionSeries>
```

### Text Animations
- Typewriter effect: use string slicing based on `useCurrentFrame()` — NEVER per-character opacity
- Word highlighting: animate a highlight underlay behind individual words using `interpolate()`
- Per-word stagger: map each word to an offset spring with `frame - (i * staggerFrames)`

### Composition Structure
- Register compositions in `src/Root.tsx` using `<Composition>`
- Required props: `id`, `durationInFrames`, `fps`, `width`, `height`, `component`
- Use 30fps for most videos; 60fps for UI-heavy smooth motion
- Standard resolution: 1920×1080 (landscape), 1080×1920 (vertical/TikTok), 1280×720 (widescreen)

### Design Principles for Quality Videos
- Use dark backgrounds (#0f0f0f, #111827) with bright accent colors for contrast
- Inter or DM Sans for body; JetBrains Mono for code; use `@remotion/google-fonts`
- Layer depth: background → mid elements → foreground text → UI chrome
- 8px grid system — all spacing in multiples of 8
- Stagger child element entrances by 4-8 frames for a polished cascade effect
- Always add fade-out on exit using reverse spring: `durationInFrames - 1*fps` delay

## Rule Files

Individual detailed rule files are available in `rules/`:
- `rules/animations.md` — fundamental animation patterns
- `rules/timing.md` — interpolation, spring, easing
- `rules/transitions.md` — TransitionSeries, fade, slide, wipe
- `rules/text-animations.md` — typewriter, word highlight, stagger
- `rules/sequencing.md` — Sequence, Series, offsets
- `rules/fonts.md` — Google Fonts, local fonts
