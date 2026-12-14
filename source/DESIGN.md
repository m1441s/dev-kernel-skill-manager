---
name: DEV KERNEL Skill Manager
description: Native macOS skill library and installation review, version 0.2
colors:
  teal: "rgb(0% 39% 39%)"
  teal-dark: "rgb(38% 84% 80%)"
  muted: "rgb(36% 36% 36%)"
  muted-dark: "rgb(76% 76% 76%)"
  back: "rgb(95.6% 95.6% 95.6%)"
  back-dark: "rgb(11.5% 11.5% 11.5%)"
  rail: "rgb(89.5% 92% 93%)"
  rail-dark: "rgb(14% 15.5% 17%)"
typography:
  library: {fontFamily: system-ui, fontSize: 24pt, fontWeight: 700}
  category: {fontFamily: system-ui, fontSize: 14pt, fontWeight: 600}
  navigation: {fontFamily: system-ui, fontSize: 13.5pt, fontWeight: 400}
  navigation-selected: {fontFamily: system-ui, fontSize: 13.5pt, fontWeight: 600}
  app: {fontFamily: system-ui, fontSize: 15pt, fontWeight: 700}
  vendor: {fontFamily: system-ui, fontSize: 10pt, fontWeight: 600, letterSpacing: 1.2pt}
  command: {fontFamily: system-ui, fontSize: 12pt}
rounded:
  control: 9pt
  warning: 10pt
  panel: 14pt
spacing:
  field: 4pt
  inline: 8pt
  group: 10pt
  row: 12pt
  section: 16pt
  detail: 18pt
  library: 20pt
  inspector: 24pt
  page: 32pt
components:
  rail-item: {height: 37pt, rounded: "{rounded.control}", typography: "{typography.navigation}"}
  rail-item-selected: {height: 37pt, rounded: "{rounded.control}", typography: "{typography.navigation-selected}"}
  search: {height: 32pt, rounded: "{rounded.control}"}
  panel: {rounded: "{rounded.panel}"}
  skill-row: {height: 54pt}
  choice: {width: 24pt, height: 26pt}
  conflict: {rounded: "{rounded.warning}", padding: "{spacing.row}"}
  disclosure-command: {typography: "{typography.command}"}
  review-sheet: {width: 620pt, height: 470pt, padding: "{spacing.inspector}"}
---
# Design System: DEV KERNEL Skill Manager

## Overview

**Creative North Star: "The Mac Skill Library"**

Version 0.2 pairs a native SwiftUI sidebar and inspector with the existing local Python engine. The library keeps the list in view while someone reads a skill, compares versions and decides where to send a selection.

The light Library capture shows the distinction between reading and choosing. API Contract is open in the inspector. Both API Contract and Build Reproducibility are checked. The footer counts both.

**Key Characteristics:**
- Cool gray sidebar, grouped rows and a persistent inspector
- Separate controls for disclosure, inspection and selection
- A visible destination and a separate installation review

## Colors

The RGB percentages encode the NSColor channel values in Window.swift. Unsuffixed tokens use Aqua and the dark variants use Dark Aqua. Settings offers System, Light and Dark. Keep the native color providers for rendering. The sidecar previews approximate native controls in light appearance.

### Primary

DK teal supplies the window tint, search focus, selected symbols and disclosure commands. Use teal at 12% opacity for Theme.active (focused skill and status strip), 15% for the current sidebar page and 19% for the selected online path.

### Neutral

Use rail for navigation, back for the workspace and muted for metadata, counts and idle symbols. Theme.ink follows NSColor.labelColor and Theme.pane follows NSColor.controlBackgroundColor. Both resolve at runtime. The sidebar separator uses ink at 10%.

### Status and categories

Issues use system orange. A conflict adds an orange wash at 14%, a warning triangle and “Different version found”. Category badges pair SF Symbols with SwiftUI colors by category index modulo 11, in this order.

| Symbol | Color |
| --- | --- |
| chevron.left.forwardslash.chevron.right | blue |
| sparkles | purple |
| paintpalette | pink |
| lock.shield | green |
| briefcase | orange |
| chart.bar | indigo |
| pencil.line | teal |
| graduationcap | brown |
| server.rack | cyan |
| checklist | mint |
| folder | gray |

## Typography

All measurements use macOS points. The sidebar pairs the app name with the tracked uppercase vendor label. The library heading fits one line down to 74% scale. Its count uses medium title3. Category names can wrap to two lines. Skill names use medium system text above a muted subheadline, each limited to one line.

Use bold largeTitle for secondary pages and discovery, bold title for inspector and review headings, and bold title2 for subsections. Inspector descriptions add 3 pt line spacing. Field labels use medium subheadline above selectable values. Counts use monospaced digits in rows and totals. The technical Markdown uses monospaced caption.

## Layout

The resizable AppKit window opens at 1190 × 760 with a 960 × 600 content minimum. The fixed 206 pt sidebar has 12 pt horizontal insets and a 1 pt separator. The inspector takes 39% of the remaining library width, clamped to 264–425 pt. The center takes the balance with 20 pt top and side insets.

The result list and inspector scroll independently. Leave 16 pt below the heading, 12 below search and 10 between groups. The selection summary stays below the list. The destination bar spans list and inspector with 20 pt horizontal and 12 pt vertical padding. Inspector fields sit 18 pt apart inside 24 pt margins.

Overview, Presets and Settings center a column up to 800 pt wide with 32 pt padding. Discover Online uses 24 pt padding and a 220–360 pt path list separated from the preview by 20 pt.

## Elevation & Depth

Pane fills separate groups from the workspace. Native dividers separate rows and columns. There are no custom shadows. macOS supplies the window, sheet, menu and alert treatments.

## Shapes

Search and sidebar highlights share the control radius. Category panels clip their contents to the panel radius. A badge is 32 pt square in the library and 46 pt in the inspector. Its radius is 27% of its side, its semibold symbol is half that side and its fill uses the symbol color at 13%. Native buttons retain platform geometry.

## Components

### Sidebar and search

The 44 pt app icon anchors the sidebar. Each plain navigation button has a 15 pt medium symbol in a 20 pt slot, 10 pt spacing and 10 pt side insets. Hover uses ink at 6.5%. Selection takes precedence, with semibold text, a teal icon and the selected accessibility trait. Settings and Scan folders (⌘R) sit at the bottom.

⌘F focuses the plain search field. Its 1 pt muted stroke at 25% becomes a 2 pt teal stroke. Use 10 pt side insets and 8 pt gaps. A clear button appears with text. The adjacent Filter menu controls source on All Skills, agent and category.

### Library and inspector

All Skills opens initially with Software Engineering expanded and API Contract focused. The screenshot shows Built-in Library after selection. A category header is at least 54 pt high with 12 pt side insets. Its chevron rotates 90° on expansion with a 160 ms ease-out. Reduce Motion removes that animation. Search forces matching groups open.

Rows inset content 56 pt from the leading edge and 12 pt from the trailing edge. Dividers begin at 52 pt. Clicking the text changes inspector focus. If that skill disappears from results, the inspector shows the first match or an empty prompt. Technical details expand below installation, source, author, license, compatibility and dependencies.

Choice uses a 16 pt medium square, filled check or filled minus with an accessible value for each state. Group checks act on visible skills with a digest and no issue. The denominator counts every shown row. An empty eligible set disables the control. Filters preserve checks and the summary reports hidden selections. Choosing a preset replaces the selection.

### Actions and feedback

Plain buttons handle row interactions, links clear filters or checks, and standard buttons handle Select and Export. The prominent action (⌘Return) requires a selection. Direct installation opens a sheet listing the destination, source paths and each Add or Back up and replace operation. Cancel dismisses the sheet. Apply confirms the change count. Manual export opens a folder chooser. Online import requires confirmation and saves an inactive copy.

During engine work the shell disables input and shows a small spinner with status text. Completed status can be dismissed. Problems appear in a native alert.

## Do's and Don'ts

- Do keep the checked total visible when filters hide skills.
- Do pair selection color with a symbol and an accessible state.
- Don't change the checked set when opening a skill for inspection.
- Don't install from the browse or import action.
