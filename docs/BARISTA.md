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
3. On GitHub, add a repository Actions **secret** named `GEMINI_API_KEY`. Copy the key from Google AI Studio; never use a repository variable, command-line argument, commit, or chat message for its value. Set the existing repository Actions variable `BARISTA_ENDPOINT` to the deployed HTTPS Worker base URL (no path). The GitHub secret is now the deployment source of truth; Cloudflare receives it as an encrypted runtime binding.
4. Run the manual Deploy Barista Worker workflow on main. Both checked and unchecked deployments use the same encrypted key uploaded atomically with code; if the secret is missing, the job fails before contacting Cloudflare. The Wrangler configuration requires it and the workflow verifies credential presence and requested live mode using /api/health without spending Gemini quota.
5. Keep the checkbox unchecked to deploy with service disabled or check it to enable live service. If recovery is needed before changing the workflow, add `GEMINI_API_KEY` as type **Secret** in the Worker's Settings → Variables and Secrets and set `BARISTA_ENABLED` as text `true` or `false` as desired. Cloudflare hides the secret value; the health endpoint shows booleans only. Rotate the GitHub secret too when rotating the Gemini credential.
6. Run Deploy Pages if necessary. The Hugo build reads `BARISTA_ENDPOINT`; without it the UI shows a fallback. The Pages UI also checks the Worker policy version. Test one real archive question and synthetic negative questions in the open window. Never intentionally exhaust provider usage.

Emergency shutdown: redeploy with enable_live unchecked. If GitHub credentials are unavailable, set `BARISTA_ENABLED=false` in the Worker dashboard and deploy that change. The static website is unaffected. PR CI never accesses provider credentials.

## v0.7.3 launch smoke checklist

- Verify the Pages deployment succeeded and the Barista header, storefront sign, schedule, links and text are readable at desktop and mobile widths. The static archive remains available when ordering is hidden.
- Confirm the Worker reports the expected policy (`archive-only-v1`) and credential readiness. Do not regenerate or disclose the key. The storefront release changes no Worker runtime code; if v0.7.2 is already deployed, no Worker redeployment is required.
- During an open window, ask one supported project question and inspect its cited archive sources. Then test synthetic privacy, mixed-topic, prompt-injection and unrelated questions and verify they are declined without sending raw questions to Gemini. Do not enter genuine private information or intentionally exhaust quota.
- For other states use the mocked browser test: old policy, offline, closed, break, cooldown, visitor limit, sold out, and recovery after opening. Confirm keyboard focus, hidden ordering, and no horizontal overflow. The test saves desktop/mobile screenshots to `reports/` for CI review; these use synthetic answers only.
- Keep the existing catalog and exact-match aliases unchanged until verified visitor feedback justifies a narrowly scoped change. Provider errors remain generic; no new prompt, credential or conversation logging is added.

## Developer validation

Run `npm run test:barista`, `npm test`, `hugo --gc --minify --panicOnWarning`, and `python -m unittest discover -s tests -v`. The build requires no provider credentials. Test real Worker deployment only when explicitly configured and authorized.

References: [Gemini API](https://aistudio.google.com/docs), [Workers](https://developers.cloudflare.com/workers/), [Durable Objects](https://developers.cloudflare.com/durable-objects/), [Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/).
