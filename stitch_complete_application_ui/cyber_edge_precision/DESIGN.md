---
name: Cyber Edge Precision
colors:
  surface: '#0f131c'
  surface-dim: '#0f131c'
  surface-bright: '#353942'
  surface-container-lowest: '#0a0e16'
  surface-container-low: '#181c24'
  surface-container: '#1c2028'
  surface-container-high: '#262a33'
  surface-container-highest: '#31353e'
  on-surface: '#dfe2ee'
  on-surface-variant: '#bac9cc'
  inverse-surface: '#dfe2ee'
  inverse-on-surface: '#2c3039'
  outline: '#849396'
  outline-variant: '#3b494c'
  surface-tint: '#00daf3'
  primary: '#c3f5ff'
  on-primary: '#00363d'
  primary-container: '#00e5ff'
  on-primary-container: '#00626e'
  inverse-primary: '#006875'
  secondary: '#b4c5ff'
  on-secondary: '#002a78'
  secondary-container: '#0053db'
  on-secondary-container: '#cdd7ff'
  tertiary: '#f2e9ff'
  on-tertiary: '#3c0091'
  tertiary-container: '#d9c8ff'
  on-tertiary-container: '#6834d1'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#9cf0ff'
  primary-fixed-dim: '#00daf3'
  on-primary-fixed: '#001f24'
  on-primary-fixed-variant: '#004f58'
  secondary-fixed: '#dbe1ff'
  secondary-fixed-dim: '#b4c5ff'
  on-secondary-fixed: '#00174b'
  on-secondary-fixed-variant: '#003ea8'
  tertiary-fixed: '#e9ddff'
  tertiary-fixed-dim: '#d0bcff'
  on-tertiary-fixed: '#23005c'
  on-tertiary-fixed-variant: '#5516be'
  background: '#0f131c'
  on-background: '#dfe2ee'
  surface-variant: '#31353e'
  surface-base: '#0B0F17'
  surface-card: '#111827'
  surface-card-hover: '#1F2937'
  border-subtle: rgba(255, 255, 255, 0.08)
  border-highlight: rgba(0, 229, 255, 0.3)
  status-success: '#10B981'
  status-warning: '#F59E0B'
  status-danger: '#EF4444'
  text-primary: '#F9FAFB'
  text-secondary: '#9CA3AF'
  text-muted: '#6B7280'
typography:
  display-hero:
    fontFamily: Plus Jakarta Sans
    fontSize: 3.5rem
    fontWeight: '800'
    lineHeight: 4rem
    letterSpacing: -0.03em
  display-hero-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 2.25rem
    fontWeight: '800'
    lineHeight: 2.75rem
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Plus Jakarta Sans
    fontSize: 2.25rem
    fontWeight: '700'
    lineHeight: 2.75rem
    letterSpacing: -0.02em
  headline-lg-mobile:
    fontFamily: Plus Jakarta Sans
    fontSize: 1.75rem
    fontWeight: '700'
    lineHeight: 2.25rem
    letterSpacing: -0.01em
  headline-md:
    fontFamily: Plus Jakarta Sans
    fontSize: 1.5rem
    fontWeight: '600'
    lineHeight: 2rem
    letterSpacing: -0.01em
  headline-sm:
    fontFamily: Plus Jakarta Sans
    fontSize: 1.25rem
    fontWeight: '600'
    lineHeight: 1.75rem
  body-lg:
    fontFamily: Inter
    fontSize: 1.125rem
    fontWeight: '400'
    lineHeight: 1.75rem
  body-md:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '400'
    lineHeight: 1.5rem
  body-sm:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: '400'
    lineHeight: 1.25rem
  label-lg:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '600'
    lineHeight: 1.25rem
    letterSpacing: 0.025em
  label-md:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: '600'
    lineHeight: 1rem
    letterSpacing: 0.05em
  label-mono:
    fontFamily: JetBrains Mono
    fontSize: 0.75rem
    fontWeight: '500'
    lineHeight: 1rem
    letterSpacing: 0.02em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1.5rem
  gutter-mobile: 1rem
  margin: 2rem
  margin-mobile: 1rem
  margin-desktop: 3rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 1rem
  space-lg: 1.5rem
  space-xl: 2rem
  space-2xl: 3rem
  space-3xl: 4rem
---

## Brand & Style
This design system defines a high-performance e-commerce and administrative experience tailored for personal computing hardware, ultra-premium laptops, and enterprise hardware management. The brand identity fuses cutting-edge technical authority with an ultra-polished, contemporary luxury aesthetic. 

Targeted at software engineers, digital creators, hardware enthusiasts, and system administrators, the interface evokes focus, technical mastery, trust, and speed. The visual language bridges **dark-mode glassmorphism** with **high-density technical modernism**. Translucent charcoal surfaces float over deep slate cosmic depths, energized by focused electric cyan luminescence and deep violet accents. Elements prioritize clean typography, high-contrast metric visualization, strict ergonomic data density, and friction-free transaction pipelines.

## Colors
The color palette relies on deep oceanic dark slate anchors paired with pure neon photonic accents:

- **Primary (`#00E5FF`)**: Electric Cyan. Used selectively for critical call-to-actions (CTAs), focus indicators, primary progress meters, active navigation links, and primary brand badges.
- **Secondary (`#2563EB`)**: Cobalt Blue. Provides structural grounding for interactive components, table row selections, secondary buttons, and administrative command buttons.
- **Tertiary (`#8B5CF6`)**: Tech Violet. Applied to premium hardware highlights, AI/spec recommendations, and analytical visualization graphs.
- **Neutral (`#0B0F17`)**: Cosmic Obsidian Slate. Forms the bedrock canvas background across customer storefronts and internal administration backplanes.

### Layering Hierarchy
- Canvas base sits at `#0B0F17`.
- Elevating surfaces transition through `#111827` (cards, modal panels, table wrappers) to `#1F2937` (active table rows, elevated hover states, search popovers).
- Structural outlines use `rgba(255, 255, 255, 0.08)` to maintain boundary definition without visual clutter.

## Typography
The system uses **Plus Jakarta Sans** for headers, marketing displays, and prominent numeric price readouts, balancing geometric authority with refined modern curvature. 

**Inter** serves as the utilitarian workhorse for body text, data matrices, technical laptop specifications (RAM, GPU clock, display refresh rates), and administrative data grids. Its optical uniformity ensures legibility against pitch-black backgrounds.

For SKUs, order tracking IDs, currency symbols, and hardware specs, **JetBrains Mono** provides technical clarity and horizontal consistency across inventory listings.

## Layout & Spacing
The layout is built on a responsive 12-column fluid grid system pinned to a maximum container width of `1440px` for the storefront and a full-bleed layout for the Admin Management Console:

- **Desktop (1024px and above)**: 12 columns, `1.5rem` (`24px`) gutters, `3rem` (`48px`) exterior margins. The admin interface deploys a persistent `260px` fixed-width left rail sidebar with fluid content scaling.
- **Tablet (768px – 1023px)**: 8 columns, `1.25rem` (`20px`) gutters, `2rem` (`32px`) margins. Sidebar collapses to an icon dock (`72px`).
- **Mobile (320px – 767px)**: 4 columns, `1rem` (`16px`) gutters, `1rem` (`16px`) margins. Admin tables transition into swipeable card views or horizontal scroll containers.

Spacing follows strict multiples of `4px` / `8px`, utilizing `space-xs` to `space-md` for compact dense data dashboards and `space-xl` through `space-3xl` for high-impact hero showcase displays.

## Elevation & Depth
Elevation is realized through translucent glass surfaces, directional photonic glimmers, and backdropped ambient depth rather than traditional drop shadows:

- **Surface Level 0 (Canvas)**: Solid `#0B0F17` without blur.
- **Surface Level 1 (Card & Section Containers)**: `#111827` rendered with an opacity of `80%`, a `12px` background Gaussian blur (`backdrop-filter: blur(12px)`), and a top-edge linear highlight border: `1px solid rgba(255, 255, 255, 0.08)`.
- **Surface Level 2 (Floating Popovers, Cart Drawer, Tooltips, Admin Dropdowns)**: `#1F2937` with `90%` opacity, `16px` blur, bordered by `1px solid rgba(255, 255, 255, 0.12)`, casting a tinted atmospheric shadow: `0 12px 32px -4px rgba(0, 0, 0, 0.6)`.
- **Surface Level 3 (Active Focus & Primary Accent Nodes)**: Subtle radial glow casting `0 0 24px -2px rgba(0, 229, 255, 0.25)` to emphasize high-intent actions, checkout totals, or order statuses.

## Shapes
The design uses roundedness factor **2** (`rounded-xl` for primary component containers).

- **Standard Inputs, Badges, & Mini Buttons**: Standard `0.5rem` (`8px`) border radius.
- **Cards, Cart Containers, Data Tables, & Modal Shells**: `1rem` (`16px`) border radius.
- **Pill Badges (Status/Tags)**: Fully rounded `9999px` to create a distinct visual contrast against rectangular product displays and tabular datasets.
- **Micro-interactions**: Corner cuts and sharp boundaries are avoided to maintain an ergonomic, premium tactile feel.

## Components

### Buttons
- **Primary Action (Add to Cart, Complete Order)**: Electric Cyan fill (`#00E5FF`) with dark obsidian text (`#0B0F17`), weight 600. On hover, background stays vivid with an ambient cyan glow (`box-shadow: 0 0 20px rgba(0, 229, 255, 0.4)`).
- **Secondary Action (Filters, Back, Details)**: Translucent surface (`rgba(255, 255, 255, 0.05)`), border `1px solid rgba(255, 255, 255, 0.12)`, text `#F9FAFB`. Hover shifts surface to `rgba(255, 255, 255, 0.1)`.
- **Danger Action (Delete Product, Cancel Order)**: Solid `#EF4444` with white text, or ghost border `rgba(239, 68, 68, 0.4)` with `#EF4444` text for table rows.

### Chips & Glowing Badges
- Status badges use pill geometry (`border-radius: 9999px`), padding `0.25rem 0.75rem`, font `label-mono`.
- **Stock Available / Order Completed**: Background `rgba(16, 185, 129, 0.12)`, border `1px solid rgba(16, 185, 129, 0.3)`, text `#10B981`.
- **Pending / Processing**: Background `rgba(245, 158, 11, 0.12)`, border `1px solid rgba(245, 158, 11, 0.3)`, text `#F59E0B`.
- **Featured Tech Specs (RTX 4090, OLED 240Hz)**: Background `rgba(139, 92, 246, 0.12)`, border `1px solid rgba(139, 92, 246, 0.3)`, text `#A78BFA`.

### Product Cards
- Built using `rounded-xl` (`16px`), `#111827` background at `80%` opacity with `backdrop-filter: blur(12px)`.
- Includes an inner padding of `1.25rem`. Image region features an elevated dark plate (`#0B0F17`) with a subtle gradient spotlight centered behind the hardware render.
- Contains product title in `headline-sm`, specs displayed via a compact list of muted metadata chips, pricing prominently styled in `Plus Jakarta Sans 700`, and a quick-action "Add to Cart" icon button.

### Form Inputs & Selectors
- Background `rgba(17, 24, 39, 0.8)`, border `1px solid rgba(255, 255, 255, 0.1)`.
- Placeholder text in `#6B7280`. Focused state triggers a crisp border transition to `#00E5FF` with a subtle offset ring: `box-shadow: 0 0 0 2px rgba(0, 229, 255, 0.2)`.
- Error validation replaces the highlight border with `#EF4444` and appends an inline helper message in `body-sm`.

### Checkboxes & Radios
- Box size `18px`, radius `4px` (checkboxes) or `50%` (radios).
- Inactive state: Border `1.5px solid #4B5563`, background transparent.
- Active state: `#00E5FF` background fill with obsidian `#0B0F17` checkmark icon.

### Data Tables (Admin Dashboard)
- Container wrapped in `rounded-xl` glass plate with full horizontal auto-overflow management.
- Table headers: `#111827` surface, uppercase `label-md` tracking at `0.05em`, text color `#9CA3AF`, subtle bottom border `1px solid rgba(255, 255, 255, 0.08)`.
- Table rows: Padding `1rem`, transition background color on hover to `rgba(255, 255, 255, 0.03)`. Monospaced IDs, numeric price outputs right-aligned, and inline action clusters (Edit, Delete, View) pinned to the right edge.