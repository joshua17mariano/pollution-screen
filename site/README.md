# Pollution Screen

A static Astro site presenting a locked study of reported industrial releases and a historical portfolio screen. The standalone site repository is retired. The site lives under `site/` in the research repository and builds from a copy of the frozen research exports. The browser does not access the research repository or request external resources.

## Run locally

Use Node.js 24 and npm. Run the commands in this guide from `site/`.

```sh
npm ci
npm run dev
```

Use the URL printed by Astro. `npm run build` creates the static site in `dist/`. `npm run check` runs TypeScript checks, verifies schemas and hashes during the build, compares numbers and chart payloads with the source JSON, scans wording and external URLs, checks page budgets, and computes color contrast.

If npm's default cache directory is unwritable, pass `--cache /tmp/pollution-site-npm` to `npm ci`.

## Open the offline preview

Open `preview/index.html` in a desktop browser using its Open File command. Keep the five HTML files in the same folder so the navigation links work. Each file includes its own styles, fonts, scripts, and page data.

To regenerate from the current static output, run:

```sh
npm run build
npm run preview:build
```

The preview script reads `dist/` and writes only to `preview/`. Browsers that block local HTML navigation need a permitted local viewer. To reproduce the screenshots with an installed Chromium, use `node scripts/capture-preview.mjs`. The `--loopback` option serves only the preview HTML files on localhost and blocks other browser requests during capture.

## Refresh the data

Supply the path to the research project's frozen site data directory. The refresh script copies each JSON file and schema into `src/data/` and updates their SHA-256 entries in `src/data/MANIFEST.json`. It reads the research files without editing them.

```sh
npm run refresh-data -- ../exports/site_data
npm run build
npm run check
npm run preview:build
```

The build checks the manifest and validates every copied export with Ajv. It embeds compact figure inputs instead of shipping the full robustness export. Only the Companies page embeds card records. The production build uses `/pollution-screen/`. Use `SITE_BASE=/project-name/` to test another path.

## Configuration

Set the site name, report URL, research repository URL, and production address in `src/site-config.json`. Use `SITE_URL` and `SITE_BASE` to override the production origin and path.

From `site/`, run `npm run check`, `npm test`, `npm run preview:build`, and `node scripts/check-links.mjs` to verify the production output and offline pages. With Chromium installed, run `node scripts/capture-preview.mjs --5k --production` to reproduce the launch screenshots locally.

The Pages workflow at the repository root is manual. It builds from `site/` and publishes the static output when Pages is configured and the workflow is dispatched.
