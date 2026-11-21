import { createServerFn } from "@tanstack/react-start"
import { configuredOrigin } from "./origin.server"

// The loader serializes the configured origin for hydration and client navigation.
// Reading window.location.origin here would switch canonicals when visiting an alias.
export const loadPublicOrigin = createServerFn({ method: "GET" }).handler(() =>
  configuredOrigin(),
)
