# 5th-street-gym-site-redesign

Redesigned one-page site for 5th Street Gym FSC, Miami Beach.

- `index.html` — the whole site (styles and scripts included).
- `logo.png` — add your logo here; a text logo shows until it exists.
- `media/` — drop videos and photos here. Each placeholder on the page shows the file name it expects (e.g. `media/sparring-01.mp4`). The lists near the bottom of `index.html` (`REELS`, `GALLERY`, `PROGRAMS`, `COACHES`, `VOICES`) control what appears.
- Phone number, hero video and optional offer end date are in `CONFIG` near the bottom of `index.html`.
- `ghl/` — the same page split up for HighLevel's page builder, with HighLevel's own Form element in place of the embedded form. See `ghl/README.md`. Rebuild it after editing `index.html` with `python3 tools/build_ghl.py`.
