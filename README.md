# StyleOS — Personal Wardrobe Intelligence

StyleOS is a Next.js web application that helps a person style the wardrobe they actually own and plan for the full journey around an event.

## Product experience

### Mandatory setup
1. A required full-length reference image, captured from head to toe in fitted, non-revealing everyday clothing. The image is sensitive personal data; production must offer explicit consent, private storage, retention controls and deletion. The prototype stores compressed images in browser local storage only and should not be used with real sensitive photos.
2. Build a visual wardrobe by adding each existing clothing/accessory item individually with its own photo and descriptive metadata. At least one item is required before the app opens.
3. Capture style language and fit preferences. The full-body image is only a rough visual reference, not a source of exact measurements, health inferences or body judgements.

### Three styling spaces
- **Wardrobe first:** multiple outfits generated from existing items.
- **New look discovery:** designed for verified product catalogue / retailer feed connections. The UI avoids fabricated products, links, prices or stock.
- **Considered edit:** keeps an existing look and proposes accessory categories that may elevate it.

### Journey-aware planning
The style studio asks for event type, dress code, expected weather, duration, travel mode, starting location and destination. Each recommendation includes the departure, event, return journey and practical essentials.

The current route logic uses user-provided start and destination as context; it does not claim live route, traffic, weather or ETA data.

## Run locally
Requires Node.js 20+.
```bash
npm install
npm run dev
```
Open http://localhost:3000.

## Deploy to Vercel
Import `Titiksha-P/StyleOS` from GitHub, use the repository root and Next.js preset, then deploy.

## Production requirements before accepting real photos
This is a browser-only product prototype, not yet a production service for sensitive data. Before real users upload body or wardrobe photos:
- add authentication and server-side authorization;
- use private object storage with signed upload/read URLs;
- add a database and row-level access controls;
- do not keep body images in localStorage; implement explicit consent, user-controlled deletion and a short retention policy;
- validate and downscale uploads server-side; strip EXIF; restrict file types and sizes;
- encrypt transport and storage; avoid public image URLs and personal data in logs;
- add privacy policy, data export/deletion and security tests.

## Integrations not yet enabled
- Verified product links and price comparisons require retailer or affiliate feeds / approved APIs.
- Real weather and routing require trusted provider integrations and environment keys.
- Image-derived body proportions require a tested pose/vision pipeline, consent and confidence reporting. This release does not pretend an image alone gives exact measurements.

## Architecture
Next.js 14 App Router, React, TypeScript, localStorage demo profile/wardrobe, deterministic transparent styling rules in `lib/styling.ts`, responsive CSS.
