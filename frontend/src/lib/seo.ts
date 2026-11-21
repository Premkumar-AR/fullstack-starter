import { courtyard, type DemoManifest, demoCanonical } from "../demos/manifest"
import project from "../project.json" with { type: "json" }

import { siteName } from "./site"

interface PageSeo {
  title: string
  description: string
  url: string
  indexable: boolean
  image?: { path: string; alt: string }
  website?: boolean
}

export function publicHead(page: PageSeo) {
  const image = page.image ?? {
    path: "/og/starter.png",
    alt: "Isometric layers representing the frontend, API and database.",
  }
  const imageUrl = new URL(image.path, page.url).href
  return {
    meta: [
      { title: page.title },
      { name: "description", content: page.description },
      {
        name: "robots",
        content:
          page.indexable && project.seo ? "index,follow" : "noindex,follow",
      },
      { property: "og:type", content: "website" },
      { property: "og:title", content: page.title },
      { property: "og:description", content: page.description },
      { property: "og:url", content: page.url },
      { property: "og:image", content: imageUrl },
      { property: "og:image:type", content: "image/png" },
      { property: "og:image:width", content: "1200" },
      { property: "og:image:height", content: "630" },
      { property: "og:image:alt", content: image.alt },
      { name: "twitter:card", content: "summary_large_image" },
      { name: "twitter:title", content: page.title },
      { name: "twitter:description", content: page.description },
      { name: "twitter:image", content: imageUrl },
      { name: "twitter:image:alt", content: image.alt },
    ],
    links: [{ rel: "canonical", href: page.url }],
    scripts:
      page.website && project.seo
        ? [
            {
              type: "application/ld+json",
              children: JSON.stringify({
                "@context": "https://schema.org",
                "@type": "WebSite",
                name: siteName,
                url: page.url,
              }).replace(/</g, "\\u003c"),
            },
          ]
        : [],
  }
}

export function demoHead(demo: DemoManifest, origin: string) {
  return publicHead({
    title: demo.seo.title,
    description: demo.seo.description,
    url: demoCanonical(demo, origin),
    indexable: demo.visibility === "public" && demo.seo.indexable,
    image: { path: demo.seo.og_image, alt: demo.seo.image_alt },
  })
}

export function sitemap(origin: string, demos: DemoManifest[] = [courtyard]) {
  const locations = new Set<string>()
  if (project.seo) {
    locations.add(new URL("/", origin).href)
    if (project.demoIntegration) {
      for (const demo of demos) {
        const url = new URL(demoCanonical(demo, origin))
        if (
          demo.seo.indexable &&
          demo.visibility === "public" &&
          url.origin === origin
        ) {
          locations.add(url.href)
        }
      }
    }
  }
  const escapeXml = (url: string) =>
    url
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&apos;")
  const rows = Array.from(
    locations,
    (url) => `  <url><loc>${escapeXml(url)}</loc></url>`,
  )
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ...rows,
    "</urlset>",
    "",
  ].join("\n")
}
