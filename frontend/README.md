# Vidya web frontend

React + TypeScript + Tailwind, designed in an AI app builder and wired to the
real backend. Everything is bundled locally: no CDNs, works offline.

## You do NOT need this folder to play

The finished site is already built into `../web/`. Just run, from the Vidya folder:

```bash
python3 server.py        # then open http://localhost:8000
```

## Only if you change the frontend

Needs Node.js (one-time install). Then, in this folder:

```bash
npm install              # once: downloads the libraries into node_modules/
npm run dev              # live-reload preview at http://localhost:5173 (start python3 server.py too)
npm run build            # type-checks, then writes the finished site into ../web/
```

## Layout

```
src/
  services/api.ts        the ONLY file that talks to the backend. It translates the
                         backend's responses (see ../API.md) into the shapes in types.ts.
                         If the backend changes, change only this file.
  types.ts               the data shapes the screens use
  views/                 one file per screen (dashboard, case, map, reviews, stats, badges, settings)
  components/            header, code editor, toasts, HelpPanel (briefing, Stuck?, dictionary)
```

Mock mode: if the server cannot be reached at all, the app shows demo data from
`../docs/api_samples.json` and a "Mock data" pill. A real server error is always
shown as an error.
