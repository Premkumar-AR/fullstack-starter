# Public pages and the Demo Hub contract

The starter runs as one application on one origin. Its sample at `/architecture` is a public, server-rendered sketchbook with a downloadable public preview image. The home page is indexable. The sample accepts visitors and sharing crawlers while requesting `noindex,follow` by default.

## Register a demo

The version-controlled [sample manifest](../frontend/src/demos/architecture.json) is the exchange format for a future, separate Demo Hub. [The Zod schema](../frontend/src/demos/manifest.ts) validates each record before using it. Publish only material cleared for public distribution in a frontend manifest, bundle or static directory.

| Field | Meaning |
| --- | --- |
| `id`, `slug`, `name` | Stable identifier, lowercase dash-separated slug and display name. The receiving registry must enforce unique IDs, slugs and claimed domains. |
| `base_path` | Absolute route mounted on this deployment. Keep the file route, links and manifest synchronized when renaming it. |
| `primary_public_url` | Absolute canonical page URL or `null` to combine the runtime `SITE_URL` and `base_path`. Use the exact path that serves the page, including its trailing-slash policy. |
| `custom_domains` | Lowercase exact hostnames for a future operator to verify and provision. An entry grants no public routing or trust by itself. |
| `visibility` | The sample serves only `public`. Setting `private` removes the public link and returns 404 for the sample. Hosting an actual private preview requires authorization on every page, asset and API. |
| `seo` | Unique title, description, local 1200 × 630 PNG path under `/og/`, image alt text and a boolean `indexable`. Private entries must be nonindexable. |

To use the contract in a hub, import the checked-in JSON during the hub's own build or review process, run the schema, then provision the accepted route. The example has no remote registration endpoint. For a dedicated demo origin, a registration might set `primary_public_url` to `https://architecture.example.com/` with the indexable flag set to `true`. Serve the advertised page **and** its preview image on that origin before switching the canonical. A sitemap includes only canonical URLs owned by its origin.

`frontend/src/project.json` controls template-wide discovery. Disabling `demoIntegration` hides the sample entry and returns 404 for its page. Disabling `seo` sets all pages to noindex, omits structured data and empties the sitemap. Social tags still describe public pages for link previews. Authentication and visibility have separate controls.

## Host a standalone project

Use a dedicated origin for a full-stack project with authentication or root-relative assets. A path on a shared host is practical for a public route built for that path. This starter's example is an actual route inside the application. It does not make a second copy of the whole starter mountable at an arbitrary prefix.

Before mounting another app under `/architecture/`, exercise nested navigation, refreshes and error pages. Set the router base path and build asset prefix, including CSS, fonts, dynamic imports and server functions. Check API, form and media URLs, redirects, password reset links, cookie paths, canonical metadata, the origin's sitemap and social images. Route the hub's own URLs and the mounted app's requests separately. Root-level `/api`, `/assets`, `/og` and `/django-admin` can conflict between projects.

Sharing a host also shares browser localStorage across paths. A path-scoped cookie limits delivery but cannot isolate same-origin JavaScript. Serve projects with different owners, authentication boundaries or sensitive data on distinct origins. Scope session and CSRF cookies to their host. Keep credentials and caches isolated by origin and project. Cache public static images separately from authenticated HTML, API and server-function responses.

Verify domain control before issuing TLS certificates or adding a Django or proxy allowlist entry. Reject unknown hosts at the edge, strip inbound forwarding headers, and set trusted forwarding values at the last controlled proxy. The backend and gateway configuration live in the repository's [deployment guide](../deployment-docker-compose.md). Django Sites can associate database records with hostnames if a future hub needs that feature. Its domain records do not configure the TanStack router or reverse proxy. [Django Sites framework](https://docs.djangoproject.com/en/stable/ref/contrib/sites/)

## Change the primary location

Set `SITE_URL` once per standalone deployment. The initializer's optional `--public-origin` stores an HTTPS default in `frontend/src/project.json` for deployments with a known canonical hostname. An explicit `SITE_URL` overrides that default. Configure Django's `FRONTEND_HOST` for account email links and trusted origins. Compose supplies its own environment values. Local tests can use an explicit loopback HTTP origin. The frontend reads the configured origin on the server and serializes it to the public route loader. The initial HTML keeps the same canonical when served through another hostname.

For a domain migration, first serve the new location and image. Change the primary URL and update the sitemap. At the TLS edge, match only the verified old hostname and path; redirect to a fixed HTTPS destination. For example, an NGINX `location = /architecture { return 308 https://architecture.example.com/; }` on the verified old domain targets the new root. Explicitly match the slash variant if it previously served traffic. Do not interpolate an inbound Host or a visitor-supplied destination. Avoid forwarding query strings containing reset or sign-in tokens. Keep all unrelated routes on their original upstream.

## Verify SSR and sharing

The initial HTTP response supplies the title, description, canonical, Open Graph and X card. `robots.txt` allows the page fetch so a crawler can read noindex. The root shell defaults to noindex for auth, dashboard and error routes. A public route must opt into indexing. [Google's noindex guidance](https://developers.google.com/search/docs/crawling-indexing/block-indexing)

With the app running, execute the public Playwright project from `frontend`. `PLAYWRIGHT_BASE_URL` names the test server. Set `SITE_URL` in the test process as well if the canonical origin differs from the address being tested.

```powershell
$env:PLAYWRIGHT_BASE_URL = 'http://localhost'
$env:SITE_URL = 'http://localhost'
bunx playwright test --project=public
```

The tests parse the initial HTTP HTML, validate manifest rules, read the PNG headers, inspect the sitemap and capture both pages at four widths. Screenshots appear under `frontend/test-results/` and in the Playwright report. After publishing, fetch the **absolute** canonical and image URLs outside the private network. Check final response codes, `image/png`, image dimensions, TLS and unauthenticated access. The gateway advertises a bounded public cache lifetime for `/og/`. Use a new image filename when replacing artwork that platforms have already cached. The starter's two original technical illustrations are distributed under the repository's MIT license.

LinkedIn Post Inspector can recrawl the published URL. For Slack, X and WhatsApp, check the public response and edge logs for the crawler, then share the canonical URL. Platforms apply independent cache, eligibility and display rules. [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/) · [Open Graph protocol](https://ogp.me/)
