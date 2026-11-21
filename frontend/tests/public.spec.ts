import { expect, test } from "@playwright/test"
import { courtyard, demoCanonical, demoManifest } from "../src/demos/manifest"
import { publicOrigin } from "../src/lib/public-url"
import { sitemap } from "../src/lib/seo"
import { homeDescription, siteName } from "../src/lib/site"
import project from "../src/project.json" with { type: "json" }

const demoEnabled = project.demoIntegration && courtyard.visibility === "public"
const demoIndexable = demoEnabled && project.seo && courtyard.seo.indexable

test("manifest and public origin validation", () => {
  for (const value of [
    "http://example.com",
    "https://x.example/path",
    "https://user:pass@x.example",
    "https://*.example.com",
    "https://x.example/?q",
    "//x.example",
  ]) {
    expect(() => publicOrigin(value)).toThrow()
  }
  expect(publicOrigin("http://localhost:5173/")).toBe("http://localhost:5173")
  expect(publicOrigin("https://app.example.com/")).toBe(
    "https://app.example.com",
  )
  for (const change of [
    { base_path: "//arbitrary.example" },
    { primary_public_url: "a broken URL" },
    { seo: { ...courtyard.seo, og_image: "/og/incompatible.jpg" } },
    { primary_public_url: "https://user:pass@arbitrary.example/app" },
    { seo: { ...courtyard.seo, og_image: "/../private/key" } },
    { custom_domains: ["*.example.com"] },
    { visibility: "private", seo: { ...courtyard.seo, indexable: true } },
  ]) {
    expect(demoManifest.safeParse({ ...courtyard, ...change }).success).toBe(
      false,
    )
  }
  const site = "https://studio.example"
  const selected = {
    ...courtyard,
    primary_public_url: null,
    visibility: "public" as const,
    seo: { ...courtyard.seo, indexable: true },
  }
  const xml = sitemap(site, [
    selected,
    selected,
    { ...selected, primary_public_url: "https://separate.example/" },
  ])
  expect(xml).not.toContain("separate.example")
  expect(xml.includes(demoCanonical(selected, site))).toBe(
    project.seo && project.demoIntegration,
  )
  expect(xml.split(demoCanonical(selected, site)).length).toBeLessThanOrEqual(2)
})

for (const route of ["/", "/architecture"]) {
  test(`initial HTML and image for ${route}`, async ({
    request,
    page,
    baseURL,
  }) => {
    const response = await request.get(route, {
      headers: { "X-Forwarded-Host": "untrusted.example" },
    })
    if (route !== "/" && !demoEnabled) {
      expect(response.status()).toBe(404)
      return
    }
    expect(response.status()).toBe(200)
    const origin = publicOrigin(
      process.env.SITE_URL ||
        project.publicOrigin ||
        baseURL ||
        "http://localhost:5173",
    )
    const home = route === "/"
    const url = home
      ? new URL("/", origin).href
      : demoCanonical(courtyard, origin)
    const title = home ? siteName : courtyard.seo.title
    const description = home ? homeDescription : courtyard.seo.description
    const imageUrl = new URL(
      home ? "/og/starter.png" : courtyard.seo.og_image,
      url,
    ).href
    // Parse the HTTP response in a detached document. Application JS never runs.
    const head = await page.evaluate(
      (html) => {
        const doc = new DOMParser().parseFromString(html, "text/html")
        return {
          title: doc.title,
          heading: doc.querySelector("h1")?.textContent,
          canonicals: [...doc.querySelectorAll('link[rel="canonical"]')].map(
            (e) => e.getAttribute("href"),
          ),
          robots: [...doc.querySelectorAll('meta[name="robots"]')].map((e) =>
            e.getAttribute("content"),
          ),
          tags: Object.fromEntries(
            [...doc.querySelectorAll("head meta")].map((e) => [
              e.getAttribute("name") || e.getAttribute("property"),
              e.getAttribute("content"),
            ]),
          ),
          jsonLd: doc.querySelector('script[type="application/ld+json"]')
            ?.textContent,
        }
      },
      await response.text(),
    )
    expect(head.title).toBe(title)
    expect(head.heading).toBe(home ? siteName : courtyard.name)
    expect(head.canonicals).toEqual([url])
    expect(head.robots).toEqual([
      (home ? project.seo : demoIndexable) ? "index,follow" : "noindex,follow",
    ])
    expect(head.tags).toMatchObject({
      description,
      "og:type": "website",
      "og:title": title,
      "og:description": description,
      "og:url": url,
      "og:image": imageUrl,
      "og:image:width": "1200",
      "og:image:height": "630",
      "twitter:card": "summary_large_image",
      "twitter:title": title,
      "twitter:description": description,
      "twitter:image": imageUrl,
    })
    expect(head.tags["og:image:alt"]).toBeTruthy()
    expect(head.tags["twitter:image:alt"]).toBe(head.tags["og:image:alt"])
    if (home && project.seo)
      expect(JSON.parse(head.jsonLd || "{}")).toMatchObject({
        "@type": "WebSite",
        url,
      })
    const image = await request.get(new URL(imageUrl).pathname)
    expect(image.status()).toBe(200)
    expect(image.headers()["content-type"]).toContain("image/png")
    const data = await image.body()
    expect(data.subarray(0, 8).toString("hex")).toBe("89504e470d0a1a0a")
    expect([data.readUInt32BE(16), data.readUInt32BE(20)]).toEqual([1200, 630])
  })
}

test("sitemap, robots and private shells agree about discovery", async ({
  request,
  page,
  baseURL,
}) => {
  const origin = publicOrigin(
    process.env.SITE_URL ||
      project.publicOrigin ||
      baseURL ||
      "http://localhost:5173",
  )
  const expected = project.seo ? [`${origin}/`] : []
  const primary = demoCanonical(courtyard, origin)
  if (demoIndexable && new URL(primary).origin === origin)
    expected.push(primary)
  const response = await request.get("/sitemap.xml")
  expect(response.headers()["content-type"]).toContain("application/xml")
  const locations = await page.evaluate(
    (text) => {
      const xml = new DOMParser().parseFromString(text, "application/xml")
      if (
        xml.documentElement.namespaceURI !==
        "http://www.sitemaps.org/schemas/sitemap/0.9"
      )
        throw Error("Invalid sitemap")
      return Array.from(xml.querySelectorAll("loc"), (el) => el.textContent)
    },
    await response.text(),
  )
  expect(locations).toEqual(expected)
  const robots = await request.get("/robots.txt")
  expect(robots.headers()["content-type"]).toContain("text/plain")
  const body = await robots.text()
  expect(body).toContain(`Sitemap: ${origin}/sitemap.xml`)
  expect(body).not.toMatch(/Disallow: \/(architecture|dashboard|login)/)
  for (const path of [
    "/dashboard",
    "/login",
    "/signup",
    "/settings",
    "/items",
    "/admin",
    "/recover-password",
  ]) {
    expect(await (await request.get(path)).text()).toContain(
      '<meta name="robots" content="noindex,follow"',
    )
  }
})

for (const width of [390, 820, 1024, 1440]) {
  test(`public pages at ${width}px`, async ({ page }, info) => {
    await page.setViewportSize({ width, height: 900 })
    await page.emulateMedia({ reducedMotion: "reduce" })
    await page.goto("/")
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(siteName)
    const capture = async (name: string) => {
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true)
      await expect
        .poll(() =>
          page
            .locator("main figure img")
            .evaluate((el) => (el as HTMLImageElement).naturalWidth),
        )
        .toBe(1200)
      const path = info.outputPath(`${name}-${width}.png`)
      await page.screenshot({ path, fullPage: true })
      await info.attach(name, { path, contentType: "image/png" })
    }
    await capture("home")
    const link = page.getByRole("link", {
      name: new RegExp(courtyard.name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")),
    })
    if (!demoEnabled) {
      await expect(link).toHaveCount(0)
      return
    }
    await link.focus()
    await page.keyboard.press("Enter")
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(
      courtyard.name,
    )
    await capture("courtyard")
    const summary = page.locator("summary").first()
    await summary.focus()
    await page.keyboard.press("Enter")
    await expect(page.locator("details").first()).toHaveAttribute("open", "")
  })
}
