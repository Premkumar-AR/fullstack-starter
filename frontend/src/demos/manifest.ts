import { z } from "zod"
import { localPath, publicOrigin } from "../lib/public-url"
import architecture from "./architecture.json" with { type: "json" }

const slug = z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/)
const path = z.string().refine(localPath, "Expected a local, absolute URL path")
const domain = z
  .hostname()
  .refine((value) => value === value.toLowerCase() && value.includes("."))

export const demoManifest = z
  .strictObject({
    id: slug,
    name: z.string().trim().min(1),
    slug,
    base_path: path,
    primary_public_url: z.url().nullable(),
    custom_domains: z.array(domain),
    visibility: z.enum(["public", "private"]),
    seo: z.strictObject({
      title: z.string().trim().min(1),
      description: z.string().trim().min(1),
      og_image: path.refine(
        (value) => value.startsWith("/og/") && value.endsWith(".png"),
        "Expected a 1200 × 630 PNG under /og/",
      ),
      image_alt: z.string().trim().min(1),
      indexable: z.boolean(),
    }),
  })
  .superRefine((manifest, ctx) => {
    if (manifest.primary_public_url) {
      let valid = false
      try {
        const url = new URL(manifest.primary_public_url)
        publicOrigin(url.origin)
        valid =
          !url.username &&
          !url.password &&
          !url.search &&
          !url.hash &&
          localPath(url.pathname) &&
          manifest.primary_public_url === url.href
      } catch {
        // Zod should return a validation issue for malformed input.
      }
      if (!valid) {
        ctx.addIssue({
          code: "custom",
          message:
            "Expected an absolute canonical URL without credentials, query or fragment",
        })
      }
    }
    if (manifest.visibility === "private" && manifest.seo.indexable) {
      ctx.addIssue({
        code: "custom",
        message: "Private demos cannot be indexable",
      })
    }
  })

export type DemoManifest = z.infer<typeof demoManifest>
export const courtyard = demoManifest.parse(architecture)

export function demoCanonical(demo: DemoManifest, origin: string) {
  return demo.primary_public_url ?? new URL(demo.base_path, origin).href
}
