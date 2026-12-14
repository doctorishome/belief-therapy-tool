# Cue Tap

A gentle tap with the member's own cue words, at fixed or random times during the hours they choose,
for cue-controlled relaxation (like a MotivAider). It runs on iPhone (added to the Home Screen, iOS 16.4 or newer),
Apple Watch (through the iPhone), Android phones (Chrome) and Android watches (through the phone).

- `public/` is the screen members see, plus the setup guides `help-iphone.html` and `help-android.html`.
- `src/` is the small server on Cloudflare that keeps each member's schedule and sends the taps.

## Preview, then members only
While `WIX_CLIENT_ID` in `wrangler.jsonc` is empty, Cue Tap runs as a private preview: no sign-in, at most 5 phones.
Once the Wix sign-in client ID is filled in, the preview stops for good and only signed-in members with an
active plan can use it. Membership is checked once a day; when it ends, the taps stop and the member is told.

## Hosting
Cloudflare Workers, free plan. In Cloudflare: Workers & Pages, Create, Import a repository, pick this repository,
set the root directory to `cue-tap`. Cloudflare builds and publishes it on its own after each change.

## Checks
`npm install`, then `node test/schedule.test.mjs` and `node test/push.test.mjs`.
`test/integration.mjs` and `test/preview.mjs` run against `npx wrangler dev` (see the comments at the top of each).
