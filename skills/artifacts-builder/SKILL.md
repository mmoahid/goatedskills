---
name: artifacts-builder
description: Suite of tools for creating elaborate, multi-component claude.ai HTML artifacts using modern frontend web technologies (React, Tailwind CSS, shadcn/ui). Use for complex artifacts requiring state management, routing, or shadcn/ui components - not for simple single-file HTML/JSX artifacts.
license: Complete terms in LICENSE.txt
related_skills:
  - frontend-design
  - premium-ui-components
  - ui-skills
  - canvas-design
  - theme-factory
routing:
  domain_keywords:
    - artifact
    - claude
    - html
    - interactive
    - widget
    - tool
    - calculator
    - visualization
    - dashboard
    - chart
    - app
  intent_patterns:
    - "(?:create|build|make)\\s+(?:a\\s+|an\\s+)?(?:artifact|interactive|widget|calculator|visualization|dashboard)"
    - "(?:claude\\.?ai|artifact)\\s+(?:html|app|tool|widget)"
  lane: codex-worker
  task_type: coding-frontend
---

# Artifacts Builder

To build powerful frontend claude.ai artifacts, follow these steps:
1. Initialize the frontend repo using `scripts/init-artifact.sh`
2. Develop your artifact by editing the generated code
3. Bundle all code into a single HTML file using `scripts/bundle-artifact.sh`
4. Display artifact to user
5. (Optional) Test the artifact

**Stack**: React 18 + TypeScript + Vite + Parcel (bundling) + Tailwind CSS + shadcn/ui

## Design & Style Guidelines

VERY IMPORTANT: To avoid what is often referred to as "AI slop", avoid using excessive centered layouts, purple gradients, uniform rounded corners, and Inter font.

## Premium Component Libraries

Before hand-coding any animated component, visual effect, or interactive UI pattern — check Magic UI, Aceternity UI, and 21st.dev first. These are copy-paste registries with production-quality implementations. **Never reinvent animated components from scratch when one of these libraries already has it.**

| Use Case | Recommended Library |
|---|---|
| Marquees, animated text, shimmer cards | Magic UI |
| Spotlight backgrounds, aurora, 3D tilt cards | Aceternity UI |
| Animated borders, beam effects, orbiting elements | Magic UI or Aceternity UI |
| Community components, specialized widgets | 21st.dev |

### Install Patterns

Run these commands **inside your artifact project directory** (after `cd <project-name>`):

**Magic UI** (`magicui.design`) — MIT licensed:
```bash
npx shadcn@latest add "https://magicui.design/r/<component-name>"
# Example — Marquee component:
npx shadcn@latest add "https://magicui.design/r/marquee"
```

**Aceternity UI** (`ui.aceternity.com`) — MIT licensed:
```bash
npx shadcn@latest add <component-url-from-aceternity>
# Or copy-paste the component source from the page directly
```

**21st.dev** (open source community registry):
```bash
npx shadcn@latest add "https://21st.dev/r/<author>/<component-name>"
```

> These are copy-paste registries — the install command drops the component source into your project. Customize colors, timing, and props from there. Don't ship defaults unchanged.

See `/home/podhi/.openclaw/workspace/docs/premium-ui-components.md` for the full component catalog across all three libraries.

## Quick Start

### Step 1: Initialize Project

Run the initialization script to create a new React project:
```bash
bash scripts/init-artifact.sh <project-name>
cd <project-name>
```

This creates a fully configured project with:
- ✅ React + TypeScript (via Vite)
- ✅ Tailwind CSS 3.4.1 with shadcn/ui theming system
- ✅ Path aliases (`@/`) configured
- ✅ 40+ shadcn/ui components pre-installed
- ✅ All Radix UI dependencies included
- ✅ Parcel configured for bundling (via .parcelrc)
- ✅ Node 18+ compatibility (auto-detects and pins Vite version)

### Step 2: Develop Your Artifact

To build the artifact, edit the generated files. See **Common Development Tasks** below for guidance.

### Step 3: Bundle to Single HTML File

To bundle the React app into a single HTML artifact:
```bash
bash scripts/bundle-artifact.sh
```

This creates `bundle.html` - a self-contained artifact with all JavaScript, CSS, and dependencies inlined. This file can be directly shared in Claude conversations as an artifact.

**Requirements**: Your project must have an `index.html` in the root directory.

**What the script does**:
- Installs bundling dependencies (parcel, @parcel/config-default, parcel-resolver-tspaths, html-inline)
- Creates `.parcelrc` config with path alias support
- Builds with Parcel (no source maps)
- Inlines all assets into single HTML using html-inline

### Step 4: Share Artifact with User

Finally, share the bundled HTML file in conversation with the user so they can view it as an artifact.

### Step 5: Testing/Visualizing the Artifact (Optional)

Note: This is a completely optional step. Only perform if necessary or requested.

To test/visualize the artifact, use available tools (including other Skills or built-in tools like Playwright or Puppeteer). In general, avoid testing the artifact upfront as it adds latency between the request and when the finished artifact can be seen. Test later, after presenting the artifact, if requested or if issues arise.

## Reference

- **shadcn/ui components**: https://ui.shadcn.com/docs/components