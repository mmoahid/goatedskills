---
name: video-editing
description: AI-driven video editing pipeline for short-form content (Reels/TikTok/Shorts). Handles multi-source footage ingestion, transcription, sentence-boundary clipping, scene assembly, caption generation, and Remotion rendering. Use when editing video, creating reels, clipping footage, or building video content from raw files.
related_skills:
  - remotion
  - video-downloader
  - ai-video-scroll-animation
  - image-enhancer
---

# Video Editing Pipeline

## Core Workflow
1. **Ingest** → download/copy all source files, probe metadata (duration, resolution, codec)
2. **Transcribe** → Whisper verbose_json with `language=en` + context prompt; get word/segment timestamps
3. **Analyze** → map each source file's content, identify usable segments, classify (talking head / b-roll / ambient)
4. **Plan edit** → build scene list from transcript segments, respecting sentence boundaries
5. **Assemble** → create Remotion composition or ffmpeg concat from scene list
6. **Render** → output at target specs, compress for delivery

## Critical Rules (Learned from Feedback)

### Multi-source usage
- **USE ALL source files.** Never build a reel from just one clip when multiple are provided.
- Map every source file's content before planning the edit. Each file gets a content summary.
- Decide per-scene which file provides the best visual AND which provides the best audio.
- Audio and visual sources can differ per scene (split A/V editing).

### Sentence boundary alignment
- **NEVER cut audio mid-sentence.** Always clip at sentence boundaries.
- Use Whisper segment timestamps as guides, but verify by checking punctuation and pause gaps.
- Add 0.05–0.1s padding before speech start to avoid clipping word onsets. NO padding after — butt-cut to next sentence.
- When a segment's `start` is within 0.5s of the previous segment's `end`, they're part of the same thought — don't split.

### Zero dead air (CRITICAL — V4 feedback)
- **There must be ZERO silence between sentences.** Not 0.1s, not 0.05s. Zero.
- Use `audioEndSec` of scene N as the exact `audioStartSec` of scene N+1 when audio is continuous.
- If there are natural pauses in the source between sentences, skip the gap by setting `audioStartSec` to the next speech onset (from Whisper segments).
- When cross-cutting between sources, the audio track must be gapless — overlap visual transitions slightly if needed.
- Test: play back the rendered audio track in isolation. If you hear ANY moment of silence between spoken words, it's a bug.

### Transcript processing
- Always force `language=en` with a context prompt describing the speaker's language mix.
- Re-run transcription if initial pass produces wrong-language output (Whisper can misdetect Hinglish/Urdu as Chinese etc.).
- Store both raw and English-forced transcripts.

### Hook design (0–3s)
- First visual change must happen within 1s.
- Hook text: 6–10 words, bold claim, no greeting, no question.
- Cut cadence in hook: sub-2s cuts.

### Scene pacing
- Talking segments: 3–8s per scene.
- B-roll inserts: 1.5–3s.
- Never hold a single shot longer than 8s in short-form.
- Total reel target: 20–45s for Reels/TikTok.

### Caption best practices
- Chunk: 2–5 words per page.
- Avoid UI overlap zones (bottom 20%, top 10%).
- Emphasize only high-salience words (numbers, names, outcomes).
- Use `@remotion/captions` with `createTikTokStyleCaptions()` when available.

### B-roll decisions
- When speaker mentions a specific thing (e.g., "first class flights", "cigar lounge"), cut to visual evidence if available in source files.
- Use Meta glasses POV footage as primary b-roll — it's authentic and unique.
- Never leave narration without visual coverage.

### Export specs
- Instagram Reels: 1080×1920, 30fps, H.264, AAC, CRF 18–22
- Telegram delivery: compress to <16MB (720×1280, CRF 28–31, 1800k maxrate)
- Always render full-quality first, then compress for delivery separately.

## Tool Stack
- **ffmpeg/ffprobe**: via Remotion's bundled binary at `remotion-lab/node_modules/@remotion/compositor-linux-x64-gnu/`
- **Whisper API**: OpenAI `whisper-1` model, verbose_json format with segment timestamps
- **Remotion**: React-based composition, `npx remotion render <id> <output>`
- **Workspace**: source files in `raw_footage/`, Remotion project in `remotion-lab/`

## Scene List JSON Format
```json
{
  "scenes": [
    {
      "id": "hook-1",
      "visualSrc": "source/mcp_video.mov",
      "audioSrc": "source/video-650.mov",
      "visualStartSec": 71.0,
      "audioStartSec": 8.0,
      "audioEndSec": 13.0,
      "caption": "If you know WhatsApp, you can build AI",
      "type": "hook",
      "notes": "First class flight POV from Meta glasses"
    }
  ]
}
```

**Duration is derived from audio boundaries** (`audioEndSec - audioStartSec`), not arbitrary frame counts. This prevents mid-sentence cuts.

## Self-Improvement Log
Track every editing session's feedback here. Read this section before each new edit.

### 2026-02-20 — V1 feedback (AR)
- **Problem:** Only used one clip, chopped it up. Should have used all 3 source files.
- **Problem:** Audio cut mid-sentence in multiple scenes.
- **Problem:** Didn't apply the sub-agent research findings.
- **Fix:** Always map all source files first. Always use sentence boundaries for audio cuts. Always read research reports before assembling.
- **Lesson:** Build scene list from transcript text first (what to say), then assign visuals second (what to show). Audio drives the edit, not video.

### 2026-02-20 — V6 feedback (AR)
- **Problem:** Still gaps, especially near the start. "AI is working for me" visual doesn't match — needs to show laptop POV, not looking to the side.
- **Root cause of gaps:** Whisper segments contain internal micro-silences (0.12–0.45s breaths/pauses WITHIN a sentence). Butt-cutting segments together doesn't remove these.
- **Fix:** Run ffmpeg silencedetect on the entire gapless audio → extract only non-silent intervals → re-concatenate. This removed 29s of silence from 118s → 89.4s of pure speech. Zero remaining silences >0.12s.
- **Fix:** For "AI is working for me" line → cut visual to Meta Glasses laptop POV (srcStartSec: 100 in MCP) so the visual matches the claim.
- **Lesson:** Sentence-level concatenation is not enough. Must run ffmpeg silence removal on the FINAL concatenated audio as a post-process step.
- **Lesson:** When speaker makes a visual claim ("AI is working for me"), the visual MUST show evidence of that claim. Match visuals to semantic content of speech.

### 2026-02-20 — V4 feedback (AR)
- **Positive:** "Not bad", "solid start", "only way to go now is up."
- **Problem:** Dead air / gaps between sentences. Even 0.1s of silence is unacceptable.
- **Fix:** Butt-cut audio segments: audioEndSec of scene N must equal audioStartSec of scene N+1 when continuous. Skip natural pauses by jumping to next Whisper speech onset.
- **Fix:** Shortened cross-fade to 2 frames (was 4-6) to eliminate visual dead time too.
- **Lesson:** This is now a PERMANENT rule: zero dead air. Check every edit by mentally playing the audio timeline.

### 2026-02-20 — V2 feedback (AR)
- **Problem:** Used Meta Glasses POV as primary footage. The Drive folder had TWO subfolders: `Osmo Pocket 3 Footage` (main camera) and `Meta Glasses POV` (b-roll). I only downloaded the Meta folder initially.
- **Problem:** Video looked squeezed/compressed — wrong aspect ratio. Source files have mixed native resolutions:
  - Osmo Pocket 3: 1512×2688 @ 60fps (native ~9:16, maps well to 1080×1920)
  - Meta Glasses: 1392×1856 and 1376×1840 (native ~3:4, gets distorted when forced to 9:16)
- **Fix:** Always probe ALL source files for resolution/aspect ratio before building composition. When mixing aspect ratios, use `objectFit: 'cover'` with intentional framing (crop center), or letterbox/pillarbox with blur fill. Never stretch.
- **Fix:** Always check the FULL Drive folder structure before assuming you have all the footage. Browse all subfolders.
- **Lesson:** The main camera footage (Osmo Pocket 3) should be primary. Meta glasses = sprinkled b-roll only.
- **Lesson:** When source aspect ratios differ from output (e.g., 3:4 source → 9:16 output), crop intelligently or use background blur fill to avoid visual distortion.
