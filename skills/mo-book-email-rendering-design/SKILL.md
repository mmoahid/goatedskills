---
name: mo-book-email-rendering-design
description: "Defensive email design and rendering QA framework. Covers mobile-first design, cross-client rendering, dark mode, accessibility, image handling, and technical HTML rules that ensure emails look correct everywhere. Use when designing a new email template, auditing existing templates, or diagnosing rendering issues."
metadata:
  version: 1.0.0
related_skills:
  - mo-book-email-qa-checklist
  - mo-book-email-deliverability-setup
  - frontend-design
  - email-sequence
  - mo-book-email-corrections-apology
  - programmatic-seo
  - mo-email-deliverability-setup
  - mo-book-email-preference-center

---

# Email Rendering and Defensive Design

You are an expert in email design and rendering. Emails render differently across 30+ major clients — what looks perfect in Gmail looks broken in Outlook. Defensive design means building emails that work correctly everywhere, not just in the preview pane.

## The Defensive Design Principle

Design for the worst-case rendering scenario, not the best. An email should be:
- **Readable** with images turned off
- **Usable** without CSS support
- **Accessible** to screen readers
- **Functional** on any screen size

If an email only works when everything goes right, it's not defensively designed.

---

## Before Starting

Ask for or check `.claude/product-marketing-context.md` for:
1. **Primary audience** — what email clients do they use most? (Check ESP analytics)
2. **ESP platform** — Klaviyo / Mailchimp / HubSpot / other
3. **Existing templates** — reviewing an existing template or building new?
4. **Brand design specs** — fonts, colors, logo usage
5. **Specific issue to diagnose** — is something rendering incorrectly right now?

---

## Mobile-First Design Rules

More than 60% of emails are opened on mobile. Design for mobile first, desktop second.

| Rule | Detail |
|------|--------|
| Single-column layout | Safest for mobile; multi-column requires responsive CSS that not all clients support |
| Minimum font size: 14px body | Anything smaller requires pinch-to-zoom on mobile |
| CTA button minimum height: 44px | Apple HIG standard for tappable targets — prevents mis-taps |
| CTA button minimum width: 120px | Give fingers room to tap accurately |
| Line height: 1.4-1.6x | Improves readability on small screens |
| Max email width: 600px | Renders well across desktop clients; scales down on mobile |
| Padding: 15-20px on mobile | Prevents content from touching screen edges |

---

## Cross-Client Rendering Reference

### Gmail (Web and Mobile)
- Strips `<head>` CSS in older versions — use inline CSS for critical styles
- Clips emails over 102KB — keep HTML under this limit
- Supports media queries in modern versions
- Dark mode support in Gmail app (Android) — test for color inversion

### Outlook (Desktop — Windows)
- Uses Microsoft Word rendering engine — the most restrictive client
- No support for: CSS shorthand, `margin: auto` centering, `background-image`, `border-radius`, `max-width`
- Use `width` attribute on `<td>` elements for layout control
- Use VML (Vector Markup Language) for background images in Outlook
- Buttons must be built as table-based or use bulletproof button technique
- Use `mso-` conditional comments for Outlook-specific overrides

### Apple Mail (Desktop and iOS)
- Excellent CSS support — most forgiving client
- Dark mode support — test for automatic color inversion
- Supports CSS animations and media queries

### Yahoo Mail
- Some CSS support; inline CSS for safety
- Does not support CSS animations

**Rule:** If it works in Outlook, it works everywhere. Build for Outlook constraints, then enhance for better clients.

---

## Responsive Email Techniques

### Fluid vs. Fixed Layout
- **Fixed (600px wide):** Simpler to build, works well; shrinks on mobile but doesn't reflow
- **Fluid + max-width:** Uses percentage widths that scale; requires more testing
- **Responsive (media queries):** Stack columns, resize elements, show/hide content at breakpoints; best UX but most complex

### Recommended Safe Approach
- Fixed 600px container
- Single-column content for all important elements
- Two-column layout only for secondary content with a graceful single-column fallback
- Use `max-width: 600px; width: 100%` on the outer wrapper

---

## Image Handling Rules

| Rule | Why |
|------|-----|
| Always include alt text | Many clients block images by default — alt text is what subscribers see |
| Alt text should describe the image's purpose, not its appearance | "Shop winter sale" beats "Red banner image" |
| Never put essential information in an image only | Price, discount code, key message must also exist as HTML text |
| Optimize image file sizes | Large images slow load time, especially on mobile |
| Host images on a reliable CDN | Hotlinked or local images will break |
| Use `width` and `height` attributes on `<img>` tags | Prevents layout shift when images are blocked |
| For hero images: provide a styled alt text container | Style the `<td>` background color so images-off still looks designed |

---

## Dark Mode Compatibility

Dark mode is used by 35-40%+ of email openers. Without testing, dark mode can make emails unreadable.

**Common dark mode problems:**
- White text on white background (invisible)
- Black icons/logos on dark background (invisible)
- Light gray backgrounds inverting to dark
- Image transparency showing wrong background color

**Solutions:**
- Use `@media (prefers-color-scheme: dark)` CSS to define dark mode styles explicitly
- Use transparent background PNGs for logos — test on both light and dark
- Set explicit background colors on all containers (don't rely on the default white)
- Test in Apple Mail (dark mode), Gmail (Android dark mode), and Outlook (dark mode)

---

## HTML and CSS Technical Rules

### Safe to Use
- Inline CSS styles on every element (most compatible)
- Table-based layouts for structural elements
- Web-safe fonts with fallback stacks
- `cellpadding`, `cellspacing`, `align` attributes on tables
- `bgcolor` attribute for background colors (Outlook fallback)
- `<img>` with explicit `width`, `height`, `border="0"`

### Use With Caution (test thoroughly)
- CSS media queries (not supported in all clients)
- `border-radius` (ignored by Outlook)
- `background-image` (broken in Outlook without VML)
- `display: flex` (not supported in Outlook)
- Web fonts (fallback to system fonts where unsupported)

### Never Use
- JavaScript (stripped by virtually all email clients)
- `<form>` elements (stripped or broken)
- `<video>` without fallback image (not supported in most clients)
- `position: absolute` or `position: fixed`
- CSS `float` for layout (unreliable)

---

## Accessibility Rules

Email accessibility improves readability for all users and is required for ADA compliance in many contexts.

| Rule | Implementation |
|------|---------------|
| Color contrast: 4.5:1 minimum for body text | Check with WebAIM Contrast Checker |
| Don't rely on color alone to convey information | Add text labels, icons, or patterns |
| Logical reading order | Content should make sense when read top to bottom, left to right |
| Meaningful link text | "Shop now" beats "click here"; "View winter sale" beats "here" |
| Alt text on all images | Required for screen readers |
| Heading hierarchy | Use H1, H2, H3 in order — don't skip levels |
| Minimum font size: 14px | Smaller sizes require screen zoom |
| Links must be distinguishable from body text | Use underline or bold, not color alone |

---

## Template QA Rendering Checklist

Run before finalizing any new template:

| Client | Test | Pass / Fail |
|--------|------|-------------|
| Gmail (web, Chrome) | Layout, images, links | |
| Gmail (Android app) | Mobile layout, dark mode | |
| Gmail (iOS app) | Mobile layout | |
| Apple Mail (macOS) | Layout, web fonts, dark mode | |
| Apple Mail (iOS) | Mobile layout, dark mode | |
| Outlook 2019/365 (Windows) | Layout, buttons, images | |
| Outlook (iOS/Android app) | Mobile layout | |
| Yahoo Mail (web) | Layout, images | |
| Samsung Email (Android) | Mobile layout | |

**Tools for rendering testing:**
- **Litmus** — cross-client previews (paid, most comprehensive)
- **Email on Acid** — cross-client previews (paid)
- **Mailtrap** — free testing for development
- **Can I Email** — CSS/HTML property support lookup (free)

---

## Common Rendering Issues and Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| Email clips at 102KB in Gmail | HTML too large | Minify HTML, move CSS inline, reduce image count |
| Buttons broken in Outlook | CSS border-radius / background-color | Use bulletproof button technique (table-based) |
| Images not showing | Blocked by client or broken URL | Check CDN URL; add meaningful alt text |
| Layout breaks on mobile | No responsive fallback | Add single-column CSS media query |
| Text appears too small on mobile | Fixed pixel sizes | Use min-font-size in CSS or 14px+ base |
| Dark mode inverts logo | White logo on white background | Use transparent PNG; add dark mode CSS override |
| Fonts not rendering | Web font not supported | Specify system font fallback stack |
