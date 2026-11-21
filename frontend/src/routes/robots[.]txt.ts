import { createFileRoute } from "@tanstack/react-router"
import { configuredOrigin } from "@/lib/origin.server"

export const Route = createFileRoute("/robots.txt")({
  server: {
    handlers: {
      GET: () => {
        const body = [
          "User-agent: *",
          "Allow: /",
          "Disallow: /api/",
          "Disallow: /django-admin/",
          "",
          `Sitemap: ${configuredOrigin()}/sitemap.xml`,
          "",
        ].join("\n")
        return new Response(body, {
          headers: { "Content-Type": "text/plain; charset=utf-8" },
        })
      },
    },
  },
})
