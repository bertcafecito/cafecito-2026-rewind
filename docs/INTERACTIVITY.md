# Interactive archive

The browser uses native custom elements and ES modules, bundled and fingerprinted by Hugo. No client-side framework, chart package, external request, or runtime backend is required. The bundle loads only on the Home, Numbers, Projects and Lessons pages.

- Monthly charts read numeric values from the rendered HTML table. The recap graphics use the same validated snapshot. Source tables are expandable rather than displayed beside duplicate charts.
- The project explorer filters existing cards by text, category and technology.
- The Lessons journal retains its native letter and build-generated keepsake downloads without JavaScript.
- The milestone journey in Projects filters existing milestone entries by month and category and can expand/collapse visible details.
- JavaScript controls are created only when a component initializes. With scripts disabled or unavailable, the tables, all project cards and open milestone details remain.
- Charts show exact values visually; the underlying semantic tables expose the same values to assistive technology. Native labeled inputs and buttons support the keyboard, and status updates announce filter results.
- Six recap PNGs are generated locally in the browser. The universe export reflects the selected metric, and the journey export includes every milestone regardless of filters.
- Repository counts may overlap and language bytes are a snapshot, not code authored during 2026. No new annual data is fabricated.

## Test

Run `npm test` with Node.js 22 or newer. This runs the built-in Node test runner, without installing any npm dependencies. CI also builds the site and verifies the Python/site tests.

For additional browser checks, after building locally, install Playwright in a separate development environment and its Chromium browser (`python -m pip install playwright`, `python -m playwright install chromium`). Run `python tests/browser/check_interactions.py`. Set `CHROMIUM_EXECUTABLE` if using an existing Chromium binary. The browser checks serve only the generated local site, exercise interaction, and verify fallback at desktop and mobile widths; they are optional developer checks, not a runtime dependency.
