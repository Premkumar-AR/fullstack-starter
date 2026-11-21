import project from "../project.json" with { type: "json" }
import { publicOrigin } from "./public-url"

export function configuredOrigin() {
  const value = process.env.SITE_URL || project.publicOrigin
  if (!value && process.env.NODE_ENV === "production") {
    throw new Error(
      "Set SITE_URL to the primary public origin before starting the frontend.",
    )
  }
  return publicOrigin(value || "http://localhost:5173")
}
