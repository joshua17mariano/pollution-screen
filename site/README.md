# Pollution Screen

A static Astro site presenting a locked study of reported industrial releases and a historical portfolio screen. The site is a separate repository and uses copied research exports. The browser does not access the research repository or request external resources.

## Run locally

Use Node.js 24 and npm.

```sh
npm ci
npm run dev
```

Use the URL printed by Astro. `npm run build` creates the static site in `dist/`. `npm run check` runs TypeScript checks, verifies schemas and hashes during the build, compares numbers and chart payloads with the source JSON, scans wording and external URLs, checks page budgets, and computes color contrast.

If npm's default cache directory is unwritable, pass `--cache /tmp/pollution-site-npm` to `npm ci`.

## Open the offline preview

Open `preview/index.html` in a desktop browser using its Open File command. Keep the four HTML files in the same folder so the navigation links work. Each file includes its own styles, fonts, scripts, and page data.

To regenerate from the current static output, run:

```sh
npm run build
npm run preview:build
```

The preview script reads `dist/` and writes only to `preview/`. Browsers that block local HTML navigation need a permitted local viewer. To reproduce the screenshots with an installed Chromium, use `node scripts/capture-preview.mjs`. The `--loopback` option serves only the four preview files on localhost and blocks other browser requests during capture.

## Refresh the data

Supply the path to the research project's frozen site data directory. The refresh script copies each JSON file and schema into `src/data/` and updates their SHA-256 entries in `src/data/MANIFEST.json`. It reads the research files without editing them.

```sh
npm run refresh-data -- ../energy-screener/exports/site_data
npm run check
```

The build checks the manifest and validates every copied export with Ajv. It embeds compact figure inputs instead of shipping the full robustness export. Only the Companies page embeds card records. The profile path `SITE_BASE=/project-name/` is available for subdirectory hosting.

## Configuration

Set the site name, contact or report URL, and research repository URL in `src/site-config.json`. The build prints one warning per unset field. Unset links do not render and the site uses the project name from its design brief until a name is configured.

The workflow in `.github/workflows/pages.yml` is manual. No remote or deployment is configured in this checkout.
