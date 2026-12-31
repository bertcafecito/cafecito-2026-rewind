# Meet the 2026 Barista

A native Hugo/JavaScript interface calls a Cloudflare Worker for live Google Gemini answers. The archive remains readable without JavaScript, credentials, AI or any third-party service.

## How the AI works

- The Worker recognizes complete, explicitly allowed archive questions and limited follow-ups. Arbitrary phrasing, personal inquiries and unrelated questions are declined locally; greetings and hours can be answered locally. This trades conversational flexibility for stronger boundaries.
- Python builds a small reviewed technical fact catalog from public numeric data and explicit project, milestone, lesson, professional-goal and architecture summaries. Personal stories, private data and unreviewed repository prose are not ingested.
- Gemini receives only the resolved canonical topic and candidate facts; raw questions and history are not transmitted. It returns fact IDs, never displayed prose. The Worker rejects unknown IDs or extra model fields and renders only its own reviewed text and source links. Selection can still be incomplete or irrelevant; no safety guarantee is claimed.
- Exact public suggested questions without history may be cached for a day, keyed by the catalog version, selected drink and model. Cache hits consume no AI quota. Cloudflare caches are geographically local.
- The application does not store questions or answers aside from eligible public cached fact responses. The browser retains up to three accepted questions in memory until cleared/refreshed. Do not enter private information. Google may use free-tier model inputs to improve its products.

## Schedule and cost controls

The shared schedule lives in `data/barista/hours.json` and is rendered by Hugo and enforced by the Worker in America/New_York. Default shifts are 08:00–10:30, 11:00–13:00, 14:00–16:00, and 16:30–20:00 daily.

The SQLite-backed Durable Object atomically reserves up to 50 live attempts per Eastern day, five per visitor per day, one per visitor per 60 seconds, two globally per UTC minute, and one Cafecito Special per visitor per day. Failed/aborted provider attempts still consume the reservation. The daily cap is shared across all visitors. Limits are intentionally conservative and can be lowered via Worker variables (not raised past the defaults without code changes). IP-derived keyed pseudonyms rotate daily and are cleared on the next day's ledger access; shared networks may share a quota. No raw IP or conversation is stored by the ledger. CORS is not authentication; the global quota is the final cost guard, and abuse can exhaust availability. Provider limits may be lower. Keep Google and Cloudflare billing disabled initially.

The Worker is disabled by default (`BARISTA_ENABLED=false`). It fails closed if the Gemini key or ledger is missing, closed, or unavailable. No live request is made until the owner enables it.

## Owner setup

1. Keep the Google API key on the free-tier Gemini project. Ensure the configured model (`gemini-3.5-flash-lite` by default) is available in your Google AI Studio project.
2. In Cloudflare, open the account overview and copy the Account ID. Create a narrowly scoped API token using the Workers edit template scoped to this account (not a global API key). If using GitHub Actions, add token as repository Actions secret `CLOUDFLARE_API_TOKEN` and account ID as repository Actions variable `CLOUDFLARE_ACCOUNT_ID`. Alternatively use local `wrangler login`.
3. Merge the reviewed PR. Run Actions → **Deploy Barista Worker** on main with enable_live unchecked, or locally generate the knowledge and deploy from the service directory: `npx wrangler@4.177.0 deploy`. Wrangler uses the free Workers plan already configured by Bert. Confirm the deployment URL.
4. Add secret `GEMINI_API_KEY` directly to the Worker (Settings → Variables and Secrets → Secret), or run `npx wrangler@4.177.0 secret put GEMINI_API_KEY` from the service directory. Enter the secret in the prompt, never on a command line or in chat.
5. Run the manual Deploy Barista Worker workflow with enable_live checked, or set `BARISTA_ENABLED=true` via Wrangler deployment. Set GitHub Actions variable `BARISTA_ENDPOINT` to the HTTPS Worker base URL without a trailing slash or /api suffix. Run Deploy Pages manually on main. The Hugo build reads `HUGO_PARAMS_BARISTAENDPOINT`; with no endpoint the UI shows a static fallback.
6. The Pages UI checks the Worker policy version and will stay offline until the current Worker has been enabled. Check /api/health, /api/status and make one real question during the open window; check the source links and Google AI Studio usage. Verify breaks, rejection of unrelated prompts, and quota state using mocked tests, never intentionally exhaust paid provider usage.

To shut the live AI down, redeploy with enable_live unchecked. The website is unaffected. No key, billing change, or live deployment is performed by PR CI.

## Developer validation

Run `npm run test:barista`, `npm test`, `hugo --gc --minify --panicOnWarning`, and `python -m unittest discover -s tests -v`. The build requires no provider credentials. Test real Worker deployment only when explicitly configured and authorized.

References: [Gemini API](https://aistudio.google.com/docs), [Workers](https://developers.cloudflare.com/workers/), [Durable Objects](https://developers.cloudflare.com/durable-objects/), [Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/).
