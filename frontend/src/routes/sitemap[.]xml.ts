import { createFileRoute } from "@tanstack/react-router"
import { configuredOrigin } from "@/lib/origin.server"
import { sitemap } from "@/lib/seo"

export const Route = createFileRoute("/sitemap.xml")({
  server: {
    handlers: {
      GET: () =>
        new Response(sitemap(configuredOrigin()), {
          headers: { "Content-Type": "application/xml; charset=utf-8" },
        }),
    },
  },
})
