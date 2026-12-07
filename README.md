# Lemon Queens

A calm logic puzzle: one lemon in every row, column and color zone, and lemons never touch, not even at the corners.
Published by Texelerate. Family beta at https://txlr8.be/lemon.

The full design (rules, gameplay, fruit ranks, sourness, daily lemon, zest economy, earning model, decisions and backlog)
lives in the design doc: https://claude.ai/artifact/G4oHAs43zGC2pA8SKveduA

## Rules in short
1. One lemon in every row, every column and every color zone; lemons never touch.
2. Every puzzle has one solution, reachable by logic alone.
3. Zest is the only currency: earned by solving, the squeeze round and the daily lemon; it climbs your rank (never goes down)
   and fills a jar you spend on hints (60), Frozen lemons (100) and, for Lemon Unlimited, extra sour hints (60).

## Files
This folder is the installable web app (PWA): `index.html`, `manifest.webmanifest`, `sw.js` (offline play),
self-hosted fonts and icons. They are generated from `src/lemon-queens.html` by `src/build_web.py`; edit the source, not these files.

Build: `python3 src/build_web.py fonts.css v48` (run from a folder holding `lemon-queens.html` and `icons/`; `fonts.css` is the
Google Fonts css2 file for Fredoka and Nunito). A merge to `main` deploys to txlr8.be/lemon (`.github/workflows/deploy-ovh.yml`).
