# StyleOS — Personal Wardrobe Intelligence

StyleOS is a journey-aware personal styling studio built with Next.js App Router.

## Implemented integrations

- **Live weather:** Open-Meteo geocoding + forecast API. No API key required. The style studio fetches destination conditions and uses apparent temperature and precipitation to influence outfit ranking.
- **Google Maps routing:** Google Routes API server route at `POST /api/route`. Supports driving, transit, walking, cycling and two-wheeler modes. Requires a Google Maps Platform key with Routes API enabled and billing configured.
- **Body proportion assistance:** MediaPipe Pose Landmarker runs in the browser through `@mediapipe/tasks-vision`. It checks full-body landmarks and calculates image-relative shoulder/hip proportions. The image is not sent to the StyleOS server by this component. These are not centimetre measurements or clothing-size predictions.
- **Shopping discovery:** Google Shopping results through SerpApi at `GET /api/products?q=...`. Shows merchant listings, available prices, source links, ratings/reviews when supplied, and the lowest listed price. Requires a SerpApi key. It does not independently certify product quality, seller trustworthiness, inventory or checkout price.

## Environment variables

Set these in Vercel Project → Settings → Environment Variables, then redeploy:

| Variable | Required for | Notes |
|---|---|---|
| `GOOGLE_MAPS_API_KEY` | Live route calculation | Enable Routes API in Google Cloud; restrict the key to the Routes API and server-side use. Billing may apply. |
| `SERPAPI_API_KEY` | Live retailer/product search | SerpApi account and usage limits/pricing apply. |

Weather and browser-side pose landmarks do not need secrets. Never expose either server API key with a `NEXT_PUBLIC_` prefix.

## Local development

Node.js 20+:

```bash
npm install
cp .env.example .env.local
npm run dev
```

## Privacy and safety

The full-body photo remains sensitive personal data. The current profile/wardrobe prototype still stores uploads in browser localStorage. Do not use this as a public production service for real body photos until authentication, private object storage, server-side authorization, deletion/export, retention policy, and secure database persistence have been implemented. MediaPipe pose processing is browser-side; no image is posted to the API routes.

## Deploy

Import `Titiksha-P/StyleOS` into Vercel using the Next.js preset and repository root. Add the two server-side environment variables above, then redeploy. The `/api/integrations` endpoint reports whether required credentials are present.
