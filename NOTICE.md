# NOTICE

**BlueForge** is a defensive hardening competition platform created by
**n0xnull (Abil Khosim)** — <https://github.com/n0xnull/BlueForge>,
<https://www.linkedin.com/in/abil-khosim-itsec/>. It is licensed under the
MIT License (see [`LICENSE`](LICENSE)); the copyright notice in that file
must be retained in all copies or substantial portions of the software,
per the license terms.

## Event branding is a skin, not a rename

BlueForge is a general-purpose, reusable platform — any school, campus, or
community running a hardening competition can self-host it and apply its
own event branding on top. When it's deployed for a specific competition
(for example **FITCOM 4.0**, organized by **Universitas Dinamika**), that
event's name/logo/colors are applied through
[`web/lib/event-branding.ts`](web/lib/event-branding.ts) — a config file
meant to be swapped per event.

**That swap changes the event skin only.** It does not, and is not meant
to, replace the platform's own identity. The BlueForge name and the
"Platform by BlueForge · n0xnull" credit are wired into layout code
([`web/components/branding.tsx`](web/components/branding.tsx),
[`web/app/layout.tsx`](web/app/layout.tsx),
[`agent/ui/templates/index.html`](agent/ui/templates/index.html)) rather
than into the swappable event config, specifically so that reskinning for
an event doesn't accidentally (or deliberately) strip platform attribution.

## Verifying authorship

Beyond the visible credit above, the deployed platform also exposes:

- An `X-Powered-By: BlueForge/n0xnull` response header on every request
  (see `web/next.config.js`).
- A small, non-intrusive console banner printed in the browser console on
  every page load (see `web/app/layout.tsx`).
- A public, HMAC-signed authorship record at `GET /api/v1/about`, signed
  with the deployment's own `AGENT_HMAC_SECRET` — a signature that can't be
  reproduced without that secret.

None of these interfere with the competition or the event branding on top
of it. They exist purely as evidence of the platform's origin, in case that
origin is ever disputed or the visible credit above is removed without
permission.

If you're organizing a competition on BlueForge and want to apply your own
event branding, that's exactly what it's designed for — please just keep
the attribution above intact, per the LICENSE.
