# Platform icons

Pack date: 2026-12-22. Tier: border/common data. Status labels per claim; re-verify triggers listed. Per-case specifics are searched live (SearchUnsearchable), never assumed from this pack.

## Apple — status: verified (primary HIG opened 2026-12-21)
- Layered icons: background + foreground layers, system applies masking/Liquid Glass effects; provide square unmasked layers, prefer vector, outline text, keep content centred, text only if essential, let system handle blur/shadow/glow.
- iOS/iPadOS/macOS 1024x1024 layered; appearances: default, dark, clear light, clear dark, tinted light, tinted dark. watchOS 1088x1088 circular; tvOS 800x480 layered; visionOS 1024x1024 circular. Core features consistent across appearances.
## Android — status: verified (Android Developers opened 2026-12-21)
- Adaptive icons: foreground/background layers, vectors preferred, optional monochrome layer; layers 108x108dp, logo 48-66dp, 66x66dp safe zone never clipped, outer 18dp reserved masking/parallax; no masks/background shadows in layers.
- From Android 16 QPR2 the system auto-themes icons lacking a monochrome layer — monochrome is not purely opt-in if brand control matters.
## Favicon/avatar — status: supported, platform-volatile
- Minimal set approx: favicon.ico 16/32/48, favicon.svg (incl. Safari 26), apple-touch-icon 180x180 opaque, manifest 192+512, maskable 512. Avatar/banner safe zones change; pixel buffers are dated implementation values.
## Re-verify triggers
New OS release, store submission, any appearance/masking change, before every delivery. App icon is never one square master.
