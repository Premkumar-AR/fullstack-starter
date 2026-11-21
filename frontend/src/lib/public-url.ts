/** Validate operator configuration without consulting request headers. */
export function publicOrigin(value: string): string {
  const url = new URL(value)
  const loopback = ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname)
  if (
    !/^https?:\/\/[^/?#\\\s]+\/?$/i.test(value) ||
    (url.protocol !== "https:" && !(loopback && url.protocol === "http:")) ||
    url.username ||
    url.password ||
    url.hostname.includes("*")
  ) {
    throw new Error(
      "SITE_URL must be an HTTPS origin (HTTP is allowed on loopback).",
    )
  }
  return url.origin
}

export function localPath(value: string): boolean {
  return (
    value === "/" ||
    /^\/(?:[a-zA-Z0-9_-]+\/)*[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9]+)?\/?$/.test(value)
  )
}
