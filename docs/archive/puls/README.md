# PULS (archived)

PULS was our first idea on 5 Dec 2026: a ring with a pulse sensor (MAX30102) and an IMU that checked a live finger and signed a CAPTCHA token. We dropped it the same day for PERPLEX, the forearm band that checks every input against muscle activity (`docs/SCOPE.md`).

These files are kept as a record of that research. Nothing here describes the current system.

| File | What it was |
|---|---|
| `SPEC.md` | PULS product spec: ring, breathing challenge, motion-to-cursor check, demo plan |
| `SECURITY.md` | PULS threat model, Ed25519 batch key, token format |
| `research-findings.md` | Research notes behind PULS (pulse liveness, sourcing, attacks) |
| `redteam-codex.md` | An outside red-team review of the PULS design |

The offline pulse experiment from the same period is in `research/ppg-spoof-experiment/`.
