# DevFlow AI Advertising Studio

Choose your presenter. Upload your brand. Let AI create the advertisement.

Create your presenter. Build your brand ambassador. Use them again and again.

DevFlow is a premium AI marketing video studio. A business uploads brand materials, chooses a library model or uploads a client photo, and the platform produces a complete advertisement — script, scenes, product placement, captions, branding, music, and a call to action. Every presenter performs like the Yuna Han cut: they walk, turn, point, and smile while they talk. The presenter is one element of the film, not the product.

## Stack

- Next.js 15 App Router + TypeScript + Tailwind
- Prisma + SQLite (Postgres-ready)
- Modular AI provider registry
- ffmpeg compositor + background render jobs
- PWA manifest + service worker

## Quick start

```bash
cp .env.example .env
npm install
npx prisma db push
npm run db:seed
npm run dev
```

Demo account: `studio@devflow.ai` / `studio1234`

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for database structure, user flow, provider ports, and the advertisement engine.

## AI providers

Providers live under `src/lib/ai` and are selected by environment configuration.

| Capability | Adapter | Credentials |
| --- | --- | --- |
| Script / analysis | Studio Copy Engine (always on) or OpenAI-compatible LLM | `OPENAI_API_KEY` optional |
| Translation | Studio translator + LLM when configured | `OPENAI_API_KEY` optional |
| Voice | OpenAI TTS / ElevenLabs studio catalog (client picks the voice) | `OPENAI_API_KEY` or `ELEVENLABS_API_KEY` |
| Photoreal stills | OpenAI Images | `OPENAI_API_KEY` |
| Full-body motion | Sora (Yuna flow: walk, turn, gesture, smile) | `OPENAI_API_KEY` — default for every model and every uploaded photo |
| Face-locked fallback | SadTalker / D-ID / Fal | `MOTION_PROVIDER=sadtalker` or hosted keys |
| Presenter identity | Studio portrait engine | none |
| Lip sync | Wav2Lip on the existing performance, then studio visemes | `WAV2LIP_DIR` optional |
| Video | ffmpeg compositor | local `ffmpeg` |
| Payments | Studio billing / Stripe-shaped | `STRIPE_SECRET_KEY` optional |

Missing vendor keys never invent a completed third-party generation. The Account screen lists each provider and the variables it needs.

## Pair Group Worldwide

A 40-second Pair Group Worldwide promo is on the studio:

- Watch: [/pair-group](/pair-group)
- Yuna-style 9:16 performance: `/demos/pair-group-worldwide-yuna.mp4`
- 16:9 talking presenter: `/demos/pair-group-worldwide-talking.mp4`
- Cinematic cut: `/demos/pair-group-worldwide.mp4`
- Re-render Yuna-style: `python3 scripts/yuna_pair_group.py`
- Re-render talking: `python3 scripts/talking_pair_group.py`
- Re-render cinematic: `python3 scripts/render_pair_group_worldwide.py`

Writing “PAIR GROUP WORLDWIDE” in the studio idea box locks the exact voice-over, 40-second landscape format, gold-and-blue stills, and captions.

## Product surfaces

- Pair Group Worldwide 16:9 Facebook promo (`/pair-group`)
- Presenter Library by marketing category and region
- Create My Presenter + My Presenters
- Advertisement wizard: write an idea **or** pick a model and a voice, then script and render
- Store screenshots: upload a sample look plus your real app screens
- Scene editor
- Brand kits, assets, templates, billing
- Render progress: Analyzing Brand → Writing Script → Creating Voice → Generating Presenter → Building Scenes → Adding Branding → Rendering Video

## Plans

Starter, Studio, and Agency plans limit custom presenters, monthly films, resolution, voice depth, and commercial usage.
