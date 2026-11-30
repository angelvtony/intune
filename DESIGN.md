# PatchOps Design System

Version: 1.0.0

## Overview

PatchOps is an enterprise infrastructure platform for predictive patch failure analytics and controlled remediation on Microsoft Intune-managed Windows endpoints. The interface is built for IT administrators who monitor fleets of devices, review machine-learning predictions, approve remediation actions and track compliance over time.

The design is dark-first, spacious and operationally efficient. It draws selectively from enterprise infrastructure conventions: surface-lift elevation rather than shadow, a single acting accent color, monospace type for machine-generated identifiers and a typography scale tuned for dense data tables. The visual tone is calm and professional, never decorative.

### Design Principles

1. **Data tables are the primary interface.** Most workflows begin in a sortable, filterable table. Tables are first-class citizens, not secondary views.
2. **Surface-lift elevation, not shadow.** Depth comes from stepping through canvas, surface and raised-surface backgrounds. No drop shadows.
3. **One acting color.** Forest green is the only accent that triggers actions. Semantic colors (amber, rust, blue) are scoped to status communication.
4. **Monospace for machine context.** Device identifiers, KB article numbers, error codes, remediation scripts and log output render in JetBrains Mono. Everything else uses Inter.
5. **Subtle borders, not heavy dividers.** A single-pixel border at the border color defines edges. Borders are felt more than seen.
6. **Spacious but not empty.** Generous internal padding inside components. Tight spacing between related elements. Clear separation between sections.
7. **Dark-only.** There is no light theme. The dark canvas is the working surface.
8. **Accessible by default.** All text meets WCAG 2.1 AA contrast minimums against its background. Focus states are visible. Interactive targets are at least 32px tall.

---

## Colors

### Surface Hierarchy

| Token | Hex | Usage |
|---|---|---|
| `canvas` | `#10171C` | Page background, the base layer |
| `sidebar` | `#151F26` | Sidebar navigation background |
| `surface` | `#1C2931` | Cards, table containers, content panels |
| `raised-surface` | `#25343C` | Elevated elements inside cards: table headers, nested panels, input backgrounds, dropdowns |
| `border` | `#35444A` | 1px borders on cards, table rows, dividers, input outlines |

Surfaces step upward in lightness. Each step is a small shift — `canvas` → `surface` → `raised-surface` — that creates layering without shadows.

### Text

| Token | Hex | Usage |
|---|---|---|
| `text-primary` | `#E8EDE8` | Headings, table cell values, labels, button text on dark surfaces |
| `text-muted` | `#9AA9A8` | Descriptions, secondary labels, timestamps, placeholder text, inactive navigation |

The two-tier text system avoids intermediate grays. Primary text is for content the user must read. Muted text is for supporting context.

### Accent and Semantic

| Token | Hex | Role | Usage |
|---|---|---|---|
| `accent-forest` | `#83AE91` | Primary action | Buttons, active navigation indicators, links, selected states, toggles, progress bars |
| `accent-forest-hover` | `#73A082` | Hover | Hovered primary buttons and links |
| `accent-forest-pressed` | `#649275` | Pressed | Active-press state on primary buttons |
| `accent-forest-muted` | `rgba(131, 174, 145, 0.12)` | Subtle background | Selected table rows, active sidebar item background tint |
| `warning-amber` | `#D9A653` | Warning | Warning badges, at-risk indicators, drift alerts |
| `warning-amber-muted` | `rgba(217, 166, 83, 0.12)` | Subtle warning background | Warning badge backgrounds, warning banner fill |
| `error-rust` | `#CE765D` | Error / critical | Error badges, failed states, destructive actions, high-risk predictions |
| `error-rust-muted` | `rgba(206, 118, 93, 0.12)` | Subtle error background | Error badge backgrounds, error banner fill |
| `info-blue` | `#83AFC4` | Informational | Information badges, sync status, tooltip accents, neutral metadata |
| `info-blue-muted` | `rgba(131, 175, 196, 0.12)` | Subtle info background | Info badge backgrounds, info banner fill |

### Semantic Mapping

| Concept | Color Token |
|---|---|
| Success / healthy / compliant / low risk | `accent-forest` |
| Warning / at-risk / medium risk / drift detected | `warning-amber` |
| Error / failed / high risk / critical | `error-rust` |
| Informational / syncing / neutral notice | `info-blue` |
| Pending / unknown / awaiting data | `text-muted` |

### On-Accent Text

| Token | Hex | Usage |
|---|---|---|
| `on-accent` | `#10171C` | Text on `accent-forest` backgrounds (buttons, badges with solid fill) |

### Contrast Ratios

All foreground-background combinations used in this system must meet WCAG 2.1 AA minimums:

| Combination | Approximate Ratio | Passes AA |
|---|---|---|
| `text-primary` on `canvas` | 11.6:1 | ✓ |
| `text-primary` on `surface` | 9.4:1 | ✓ |
| `text-primary` on `raised-surface` | 7.6:1 | ✓ |
| `text-muted` on `canvas` | 5.6:1 | ✓ |
| `text-muted` on `surface` | 4.6:1 | ✓ (AA for normal text) |
| `accent-forest` on `canvas` | 6.2:1 | ✓ |
| `on-accent` on `accent-forest` | 5.1:1 | ✓ |

---

## Typography

### Font Families

| Family | Usage |
|---|---|
| `Inter, system-ui, -apple-system, sans-serif` | All interface text: headings, body, labels, buttons, navigation |
| `"JetBrains Mono", ui-monospace, "Cascadia Code", "Fira Code", monospace` | Device names, KB numbers, error codes, script content, log output, hashes, identifiers |

Inter is loaded at weights 400, 500 and 600. JetBrains Mono is loaded at weight 400 only.

### Type Scale

| Token | Size | Weight | Line Height | Letter Spacing | Usage |
|---|---|---|---|---|---|
| `page-title` | 20px | 600 | 1.3 | −0.2px | Page-level headings (Devices, Predictions, Remediation) |
| `section-title` | 16px | 600 | 1.4 | 0 | Section headings within a page, card titles |
| `subsection-title` | 14px | 600 | 1.4 | 0 | Subsection headings, widget titles, detail panel headings |
| `body` | 14px | 400 | 1.55 | 0 | Default running text, table cells, descriptions |
| `body-medium` | 14px | 500 | 1.55 | 0 | Emphasized body text, navigation items, form labels |
| `small` | 13px | 400 | 1.45 | 0 | Helper text, secondary metadata, timestamps |
| `caption` | 12px | 500 | 1.4 | 0 | Table column headers, badge labels, legend labels |
| `eyebrow` | 11px | 600 | 1.3 | 0.5px | Uppercase section markers, overline labels |
| `button` | 13px | 600 | 1 | 0 | Button labels |
| `stat-value` | 28px | 700 | 1.1 | −0.5px | KPI card values, large metric numbers |
| `stat-value-sm` | 20px | 700 | 1.2 | −0.3px | Secondary metric values, inline stats |
| `mono` | 13px | 400 | 1.5 | 0 | Monospace text: identifiers, codes, scripts |
| `mono-small` | 12px | 400 | 1.5 | 0 | Smaller monospace: log lines, inline code |

### Typography Rules

- Headings use Inter at weight 600. Display headings are restrained — `page-title` at 20px is the largest heading in the application. This is an operational interface, not a marketing surface.
- Body text is Inter 14px 400. When body text needs emphasis (form labels, nav items), step to weight 500 rather than bolding.
- Table column headers use `caption` (12px 500) in `text-muted` color, uppercase. Table cell content uses `body` (14px 400) in `text-primary`.
- Stat values on KPI cards use `stat-value` (28px 700) or `stat-value-sm` (20px 700). These are the only places large bold type appears.
- Monospace text uses JetBrains Mono at 13px or 12px. It is never used for headings, labels or prose.

---

## Spacing

### Spacing Scale

| Token | Value | Usage |
|---|---|---|
| `space-1` | 4px | Minimum gap: between badge icon and label, between radio dot and text |
| `space-2` | 8px | Tight gap: between related elements in a group, internal icon padding |
| `space-3` | 12px | Default component padding: button padding, input padding, table cell horizontal padding |
| `space-4` | 16px | Card padding, gap between form fields, table cell vertical spacing |
| `space-5` | 20px | Card internal sections, panel padding |
| `space-6` | 24px | Gap between cards in a grid, section gap within a page |
| `space-8` | 32px | Major section separation |
| `space-10` | 40px | Page-level padding, top/bottom content margin |
| `space-12` | 48px | Large section breaks |

### Spacing Rules

- Component interiors use `space-3` (12px) to `space-5` (20px).
- Gaps between sibling components (cards in a row, form fields in a column) use `space-4` (16px) to `space-6` (24px).
- Page-level content sits inset `space-6` (24px) from the edges of the content area.
- Sections within a page are separated by `space-8` (32px).

---

## Layout

### Application Shell

```
┌─────────────────────────────────────────────────────────────┐
│ Header (height: 56px, background: canvas, bottom-border)    │
├──────────┬──────────────────────────────────────────────────┤
│ Sidebar  │ Content Area                                     │
│ 240px    │ Scrollable, padded space-6 on all sides          │
│ collapsed│                                                  │
│ 64px     │                                                  │
│          │                                                  │
│ bg:      │ bg: canvas                                       │
│ sidebar  │                                                  │
│          │                                                  │
│ fixed    │                                                  │
│ height:  │                                                  │
│ 100vh    │                                                  │
└──────────┴──────────────────────────────────────────────────┘
```

### Sidebar

| Property | Value |
|---|---|
| Width (expanded) | 240px |
| Width (collapsed) | 64px |
| Background | `sidebar` (#151F26) |
| Border right | 1px solid `border` |
| Padding top | `space-4` (16px) |
| Padding horizontal | `space-3` (12px) |

**Logo area:** Top of sidebar, height 48px, horizontally padded `space-3`. Shows application wordmark in `text-primary` or icon-only when collapsed.

**Navigation items:**

| Property | Default State | Active State | Hover State |
|---|---|---|---|
| Height | 36px | 36px | 36px |
| Border radius | 6px | 6px | 6px |
| Background | transparent | `accent-forest-muted` | `rgba(232, 237, 232, 0.06)` |
| Text color | `text-muted` | `text-primary` | `text-primary` |
| Icon color | `text-muted` | `accent-forest` | `text-primary` |
| Font | `body-medium` (14px 500) | `body-medium` (14px 500) | `body-medium` (14px 500) |
| Left indicator | none | 3px solid `accent-forest` bar on left edge of sidebar | none |
| Padding | 8px 12px | 8px 12px | 8px 12px |
| Icon size | 18px | 18px | 18px |
| Gap (icon to label) | `space-2` (8px) | `space-2` (8px) | `space-2` (8px) |

**Navigation groups:** Separated by a 1px `border` horizontal rule with `space-4` (16px) vertical margin. Group labels use `eyebrow` (11px 600, uppercase, `text-muted`), padded `space-3` left.

**User area:** Bottom of sidebar, above 1px `border` separator. Shows avatar (32px circle), name in `body-medium`, role in `small` with `text-muted` color. `space-4` padding.

### Header

| Property | Value |
|---|---|
| Height | 56px |
| Background | `canvas` |
| Border bottom | 1px solid `border` |
| Padding horizontal | `space-6` (24px) |
| Position | Sticky top |

**Left section:** Breadcrumb trail. Segments in `small` (13px 400) with `text-muted` color. Current segment in `body-medium` with `text-primary` color. Separator: `/` or chevron icon in `text-muted`. Max 3 visible segments; collapse middle segments behind `...` on overflow.

**Right section:** Actions cluster with `space-3` (12px) gap between items.
- Search trigger: 32px icon button, Lucide `Search` icon.
- Notifications: 32px icon button, Lucide `Bell` icon, with dot indicator using `error-rust` when unread.
- User avatar: 32px circle.

### Content Area

| Property | Value |
|---|---|
| Background | `canvas` |
| Padding | `space-6` (24px) all sides |
| Max width | None — fills available space |
| Overflow | Vertical scroll |

**Page header pattern:** Appears at the top of every page within the content area.
- Title in `page-title` (20px 600), `text-primary`.
- Optional description in `body` (14px 400), `text-muted`, immediately below.
- Optional action buttons right-aligned at the same vertical level as the title.
- `space-6` (24px) below the page header before content begins.

---

## Border Radius

| Token | Value | Usage |
|---|---|---|
| `radius-sm` | 4px | Small inline elements: badges, pills, inline code |
| `radius-md` | 6px | Controls: buttons, inputs, selects, navigation items, dropdowns |
| `radius-lg` | 8px | Containers: cards, table wrappers, modals, panels |

The scale is short and stops early. Nothing in the application uses a radius larger than 8px. Full-round (pill) is used only for avatar images and status indicator dots.

---

## Components

### Buttons

**Primary button:**

| Property | Value |
|---|---|
| Background | `accent-forest` |
| Text | `on-accent`, `button` font (13px 600) |
| Height | 36px |
| Padding | 8px 16px |
| Border radius | `radius-md` (6px) |
| Hover background | `accent-forest-hover` |
| Pressed background | `accent-forest-pressed` |
| Disabled | Opacity 0.4, cursor not-allowed |
| Focus | 2px solid `accent-forest` outline, 2px offset |
| Icon (optional) | 16px, left of label, `space-2` gap |

**Secondary button:**

| Property | Value |
|---|---|
| Background | `surface` |
| Border | 1px solid `border` |
| Text | `text-primary`, `button` font |
| Height | 36px |
| Padding | 8px 16px |
| Border radius | `radius-md` (6px) |
| Hover background | `raised-surface` |
| Focus | 2px solid `accent-forest` outline, 2px offset |

**Ghost button:**

| Property | Value |
|---|---|
| Background | transparent |
| Text | `text-muted`, `button` font |
| Height | 36px |
| Padding | 8px 12px |
| Border radius | `radius-md` (6px) |
| Hover background | `rgba(232, 237, 232, 0.06)` |
| Hover text | `text-primary` |
| Focus | 2px solid `accent-forest` outline, 2px offset |

**Danger button:**

| Property | Value |
|---|---|
| Background | `error-rust` |
| Text | `text-primary`, `button` font |
| Height | 36px |
| Padding | 8px 16px |
| Border radius | `radius-md` (6px) |
| Hover background | `#B8674F` |
| Focus | 2px solid `error-rust` outline, 2px offset |

**Icon button:**

| Property | Value |
|---|---|
| Size | 32px × 32px |
| Background | transparent |
| Icon color | `text-muted` |
| Border radius | `radius-md` (6px) |
| Hover background | `rgba(232, 237, 232, 0.06)` |
| Hover icon color | `text-primary` |
| Focus | 2px solid `accent-forest` outline, 2px offset |

### Badges

Badges communicate status. They do not trigger actions.

| Variant | Background | Text Color | Usage |
|---|---|---|---|
| Success | `accent-forest-muted` | `accent-forest` | Healthy, compliant, low risk, completed, verified |
| Warning | `warning-amber-muted` | `warning-amber` | At risk, medium risk, pending review, drift detected |
| Error | `error-rust-muted` | `error-rust` | Failed, high risk, critical, rejected |
| Info | `info-blue-muted` | `info-blue` | Syncing, informational, in progress |
| Neutral | `rgba(154, 169, 168, 0.12)` | `text-muted` | Unknown, not applicable, no data |

**Badge structure:**
- Height: 22px.
- Padding: 2px 8px.
- Border radius: `radius-sm` (4px).
- Font: `caption` (12px 500).
- Optional dot indicator: 6px circle of the text color, `space-1` left gap.

### Inputs

**Text input:**

| Property | Value |
|---|---|
| Height | 36px |
| Background | `raised-surface` |
| Border | 1px solid `border` |
| Border radius | `radius-md` (6px) |
| Text | `text-primary`, `body` font (14px 400) |
| Placeholder | `text-muted` |
| Padding | 8px 12px |
| Focus border | 1px solid `accent-forest` |
| Focus ring | 0 0 0 2px `accent-forest-muted` (box-shadow) |
| Error border | 1px solid `error-rust` |
| Error message | `small` (13px 400) in `error-rust`, `space-1` below input |
| Disabled | Opacity 0.4, cursor not-allowed |
| Label | `body-medium` (14px 500), `text-primary`, `space-1` below label |

**Select:**

Same dimensions and styling as text input. Dropdown indicator: Lucide `ChevronDown` icon, 16px, `text-muted`, right-aligned inside the input.

**Dropdown menu (select, context menus):**

| Property | Value |
|---|---|
| Background | `raised-surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Shadow | none |
| Item height | 36px |
| Item padding | 8px 12px |
| Item hover background | `rgba(232, 237, 232, 0.06)` |
| Item text | `body` (14px 400), `text-primary` |
| Separator | 1px solid `border`, margin `space-1` vertical |

**Textarea:**

Same styling as text input. Minimum height: 80px. Resizable vertically.

**Checkbox:**

| Property | Value |
|---|---|
| Size | 16px × 16px |
| Border radius | 3px |
| Unchecked | 1px solid `border`, transparent fill |
| Checked | `accent-forest` fill, check icon in `on-accent` |
| Indeterminate | `accent-forest` fill, minus icon in `on-accent` |
| Label | `body` (14px 400), `space-2` gap |

**Toggle (switch):**

| Property | Value |
|---|---|
| Track width | 36px |
| Track height | 20px |
| Border radius | 10px (pill) |
| Off | `border` background |
| On | `accent-forest` background |
| Thumb | 16px circle, `text-primary`, inset 2px |
| Label | `body` (14px 400), `space-2` gap |

### Cards

Cards group related content on the `surface` background.

| Property | Value |
|---|---|
| Background | `surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Padding | `space-5` (20px) |
| Inner heading | `section-title` (16px 600), `text-primary` |
| Inner body | `body` (14px 400), `text-primary` or `text-muted` |

Cards do not have shadows. Cards do not have hover states unless they are clickable, in which case hover adds background `raised-surface`.

### KPI Cards

KPI cards display a single metric with optional trend.

| Property | Value |
|---|---|
| Background | `surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Padding | `space-5` (20px) |
| Label | `caption` (12px 500), `text-muted`, uppercase |
| Value | `stat-value` (28px 700), `text-primary` |
| Trend | `small` (13px 400), color depends on direction (forest for positive, rust for negative, muted for neutral) |
| Trend icon | 14px Lucide `TrendingUp` / `TrendingDown` / `Minus` |

KPI cards are arranged in a row using CSS grid. At desktop widths, 4 or 5 cards per row. The row collapses to 2 per row on tablet and 1 per row on mobile.

### Data Tables

Data tables are the primary interaction surface. They are built to handle hundreds of rows with sorting, filtering and pagination.

**Table container:**

| Property | Value |
|---|---|
| Background | `surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Overflow | Hidden (border radius clipping) |

**Table header row:**

| Property | Value |
|---|---|
| Background | `raised-surface` |
| Height | 40px |
| Cell padding | 8px 12px |
| Text | `caption` (12px 500), `text-muted`, uppercase |
| Sort indicator | Lucide `ArrowUp` / `ArrowDown`, 14px, `text-muted`; active: `text-primary` |
| Border bottom | 1px solid `border` |

**Table body rows:**

| Property | Value |
|---|---|
| Height | 44px (minimum) |
| Cell padding | 10px 12px |
| Text | `body` (14px 400), `text-primary` |
| Row border | 1px solid `border` between rows |
| Hover background | `rgba(232, 237, 232, 0.03)` |
| Selected background | `accent-forest-muted` |
| Stripe | None — use row borders, not zebra striping |

**Table footer / pagination:**

| Property | Value |
|---|---|
| Background | `raised-surface` |
| Height | 44px |
| Padding | 8px 12px |
| Text | `small` (13px 400), `text-muted` |
| Page buttons | Ghost button style, 28px height |
| Active page | `accent-forest` text |

**Column types:**

| Data Type | Rendering |
|---|---|
| Device name / identifier | `mono` font (JetBrains Mono 13px), `text-primary` |
| KB article number | `mono` font, `text-primary` |
| Status | Badge component |
| Risk score | Badge with appropriate semantic color |
| Percentage | `body` font with `%` suffix |
| Date/time | `small` font, `text-muted`, relative or absolute format |
| Actions | Icon buttons, right-aligned |

**Table toolbar (above table, inside container):**

| Property | Value |
|---|---|
| Height | 48px |
| Padding | 8px 12px |
| Background | `surface` |
| Border bottom | 1px solid `border` |
| Search input | 240px width, inline |
| Filter controls | Secondary button style |
| Bulk actions | Appear when rows are selected |

### Charts and Data Visualization

Charts use Recharts and follow the application's color system.

**Chart container:**

| Property | Value |
|---|---|
| Background | `surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Padding | `space-5` (20px) |
| Title | `section-title` (16px 600), `text-primary` |

**Chart colors (ordered palette for multi-series):**

| Index | Hex | Semantic Mapping |
|---|---|---|
| 1 | `#83AE91` | Primary series / success / low risk |
| 2 | `#83AFC4` | Secondary series / informational |
| 3 | `#D9A653` | Warning / medium risk |
| 4 | `#CE765D` | Error / high risk |
| 5 | `#9AA9A8` | Neutral / comparison baseline |
| 6 | `#5B8A6A` | Darker forest variant |
| 7 | `#6A9FB0` | Darker blue variant |

**Chart axes:**
- Axis lines: `border` color (#35444A).
- Tick labels: `caption` (12px 500), `text-muted`.
- Grid lines: `rgba(53, 68, 74, 0.5)`, dashed.
- No background grid fill.

**Chart tooltip:**

| Property | Value |
|---|---|
| Background | `raised-surface` |
| Border | 1px solid `border` |
| Border radius | `radius-md` (6px) |
| Padding | `space-3` (12px) |
| Label text | `caption` (12px 500), `text-muted` |
| Value text | `body-medium` (14px 500), `text-primary` |
| Shadow | None |

**Chart legend:**
- Position: Below chart, horizontally centered.
- Dot indicator: 8px circle of series color.
- Label: `caption` (12px 500), `text-muted`, `space-2` gap from dot, `space-4` gap between legend items.

**SHAP waterfall charts:**
- Positive contributions: `accent-forest`.
- Negative contributions: `error-rust`.
- Base value line: `text-muted`, dashed.
- Feature labels: `mono` (13px 400), `text-primary`.
- Value labels: `small` (13px 400), `text-primary`.

**Risk distribution:**
- Use stacked horizontal bars or donut charts.
- Low risk: `accent-forest`. Medium: `warning-amber`. High: `error-rust`. Unknown: `text-muted`.

### Dialogs and Modals

**Modal overlay:**

| Property | Value |
|---|---|
| Backdrop | `rgba(16, 23, 28, 0.75)` |
| Modal background | `surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Padding | `space-6` (24px) |
| Width | 480px default; 640px for wide dialogs |
| Max height | 85vh |
| Overflow | Vertical scroll on body |

**Modal header:**
- Title in `section-title` (16px 600), `text-primary`.
- Close button: icon button with Lucide `X`, top-right.
- Border bottom: 1px solid `border`.
- Padding bottom: `space-4` (16px).

**Modal body:**
- Padding top: `space-4` (16px).
- Body text in `body` (14px 400).

**Modal footer:**
- Border top: 1px solid `border`.
- Padding top: `space-4` (16px).
- Buttons right-aligned, `space-3` (12px) gap between buttons.
- Primary action on the right. Cancel on the left of the action group.

**Confirmation dialog** (for destructive actions like approving remediation):
- Icon: Lucide `AlertTriangle` in `warning-amber`, 24px, centered above title.
- Title: Clear action statement ("Approve remediation for 3 devices?").
- Body: Consequence description in `text-muted`.
- Buttons: "Cancel" (ghost) and "Approve" (primary) or "Reject" (danger).

### Notifications and Toasts

**Toast:**

| Property | Value |
|---|---|
| Position | Bottom-right, `space-6` from edges |
| Background | `raised-surface` |
| Border | 1px solid `border` |
| Border radius | `radius-lg` (8px) |
| Padding | `space-3` (12px) `space-4` (16px) |
| Width | 360px |
| Icon | 18px, semantic color (forest/amber/rust/blue) |
| Title | `body-medium` (14px 500), `text-primary` |
| Message | `small` (13px 400), `text-muted` |
| Dismiss | Icon button, Lucide `X`, 16px |
| Duration | 5 seconds default, persistent for errors |
| Stacking | Max 3 visible, `space-2` gap |

**Inline banner (for in-page alerts):**

| Variant | Left border color | Icon | Background |
|---|---|---|---|
| Info | `info-blue` | Lucide `Info` | `info-blue-muted` |
| Warning | `warning-amber` | Lucide `AlertTriangle` | `warning-amber-muted` |
| Error | `error-rust` | Lucide `AlertCircle` | `error-rust-muted` |
| Success | `accent-forest` | Lucide `CheckCircle` | `accent-forest-muted` |

Banners have a 3px left border, `radius-md` right corners, `space-4` padding, and span the full content width.

### Forms

**Form layout:**
- Labels above inputs, `space-1` (4px) gap.
- Fields stacked vertically, `space-4` (16px) gap between fields.
- Form sections separated by `space-6` (24px) and optional section title.
- Required indicator: `*` in `error-rust` after label text.
- Help text below input: `small` (13px 400), `text-muted`.
- Error text below input: `small` (13px 400), `error-rust`, replaces help text.
- Submit button row: right-aligned, `space-8` (32px) above, bordered top with 1px `border`.

**Form width:** Maximum 560px for single-column forms. Two-column layout where appropriate at desktop widths, with `space-6` column gap.

### Loading States

**Skeleton placeholders:**
- Background: `raised-surface`.
- Animation: subtle pulse (opacity 0.5 → 1.0, 1.5s ease-in-out, infinite).
- Shape: Matches the component being loaded (rectangle for text lines, rounded rectangle for cards, circle for avatars).
- Table skeleton: Show 5 placeholder rows with animated bars in each cell column.

**Spinner:**
- Size: 20px default, 16px small, 32px large.
- Color: `accent-forest`.
- Style: Border-based spinner (2px border, `accent-forest` partial arc).
- Placement: Inline centered in the loading region.

**Full-page loading:** Centered spinner with `text-muted` label beneath: "Loading devices..." or similar contextual text.

### Empty States

**Empty state container:**

| Property | Value |
|---|---|
| Padding | `space-12` (48px) vertical, centered |
| Icon | Lucide contextual icon (e.g., `Monitor` for devices, `BarChart3` for predictions), 48px, `text-muted` |
| Title | `section-title` (16px 600), `text-primary` |
| Description | `body` (14px 400), `text-muted`, max-width 400px, centered |
| Action | Primary button (optional) |

### Error States

**Full-page error:**
- Same layout as empty state.
- Icon: Lucide `AlertCircle`, 48px, `error-rust`.
- Title: Clear error statement.
- Description: Recovery instructions.
- Action: "Retry" primary button.

**Inline error (within a card or section):**
- Same as inline error banner.
- Include retry action when applicable.

### Tooltips

| Property | Value |
|---|---|
| Background | `raised-surface` |
| Border | 1px solid `border` |
| Border radius | `radius-md` (6px) |
| Padding | `space-2` (8px) `space-3` (12px) |
| Text | `small` (13px 400), `text-primary` |
| Max width | 240px |
| Arrow | 6px, matches background |
| Delay | 300ms show, immediate hide |

---

## Responsive Behavior

### Breakpoints

| Name | Width | Purpose |
|---|---|---|
| `sm` | < 640px | Mobile — not a primary target but functional |
| `md` | 640–1023px | Tablet — sidebar collapses |
| `lg` | 1024–1279px | Small desktop — full layout, tighter spacing |
| `xl` | ≥ 1280px | Desktop — primary target layout |

PatchOps is a desktop-first application. The primary target viewport is 1280px and above. Narrower viewports are supported but not the primary design target.

### Responsive Rules

**Sidebar:**
- ≥ 1024px: Expanded sidebar (240px), user can toggle to collapsed (64px).
- < 1024px: Sidebar auto-collapses to 64px (icons only). Click to expand as an overlay.
- < 640px: Sidebar hidden. Accessible from a hamburger menu in the header.

**Data tables:**
- ≥ 1280px: All columns visible.
- 1024–1279px: Less critical columns hidden, accessible via column toggle.
- < 1024px: Table becomes a card-list layout — each row renders as a stacked card.

**KPI card rows:**
- ≥ 1280px: 4–5 cards per row.
- 1024–1279px: 3 cards per row.
- 640–1023px: 2 cards per row.
- < 640px: 1 card per row.

**Charts:**
- Charts fill their container width.
- Below 640px, legends move to below the chart.
- Tooltip touch behavior: tap to show, tap elsewhere to dismiss.

**Modals:**
- Below 640px: Modals become full-screen sheets sliding up from the bottom.

---

## Accessibility

### Keyboard Navigation

- All interactive elements are reachable via Tab.
- Tab order follows visual reading order: sidebar top-to-bottom, then header left-to-right, then content area top-to-bottom, left-to-right.
- Escape closes the topmost modal, dropdown or popover.
- Enter or Space activates buttons and toggles.
- Arrow keys navigate within table rows, dropdown options and tabs.

### Focus Indicators

- All focusable elements display a 2px solid `accent-forest` outline with 2px offset on `:focus-visible`.
- Focus outlines are suppressed on mouse click (`:focus:not(:focus-visible)`).

### Aria Attributes

- Tables use `role="table"` with `aria-sort` on sortable column headers.
- Status badges include `aria-label` with the full status text.
- Modals use `role="dialog"` with `aria-modal="true"` and `aria-labelledby` pointing to the title.
- Toast notifications use `role="alert"`.
- Loading spinners use `aria-label="Loading"`.
- Icon buttons use `aria-label` describing the action.

### Color Independence

- Status is never communicated by color alone. Every colored badge includes a text label. Every chart series includes a legend with text labels.
- Error states include both red color and an error icon or error text.

---

## Do's and Don'ts

### Do

- Use `surface` for every content card and table wrapper. Consistency makes the layout feel engineered.
- Keep data tables as the primary view for list pages. Avoid card grids as default for data that has columns.
- Use `accent-forest` only for elements that act — primary buttons, links, active indicators, toggles. It is the only "loud" color.
- Use semantic status colors (amber, rust, blue) only in badges, banners and chart series — never on buttons except the danger button.
- Render device IDs, KB numbers, error codes and log output in JetBrains Mono. It signals "this is machine-generated."
- Use `eyebrow` type (11px 600, uppercase) above page sections to label what the section contains.
- Keep headings restrained. 20px is the page title. 16px is a section title. The interface is not a marketing page.
- Show loading skeletons that match the shape of the content being loaded. Users should know what to expect.
- Always provide an empty state when a table or list has no data. The empty state should explain why and offer an action.

### Don't

- Do not add drop shadows to cards, modals or dropdowns. Surface-lift and 1px borders carry the depth.
- Do not use gradients on surfaces or buttons.
- Do not introduce additional accent colors. Amber, rust and blue are semantic — they do not act as accents.
- Do not round cards beyond 8px. The interface is not bubbly.
- Do not use zebra striping on tables. Use 1px row borders instead.
- Do not use decorative animations. Transitions are limited to hover states (150ms ease), modal open/close (200ms ease-out) and toast slide-in (200ms ease-out).
- Do not use large hero headings. The largest heading in the application is 20px.
- Do not center-align body text. Text is left-aligned. Only empty-state descriptions and stat values are centered.
- Do not use colored backgrounds for entire page sections. The canvas is always `canvas`. Cards use `surface`. That is the full surface palette.
- Do not use chatbot or AI assistant UI patterns as primary navigation. The interface is a structured operational dashboard.
- Do not create glassmorphic surfaces, neon glows or translucent overlays (except the modal backdrop).
- Do not use more than three levels of surface depth. Canvas, surface and raised-surface are the full hierarchy.
