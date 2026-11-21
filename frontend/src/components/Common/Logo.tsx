import { Link } from "@tanstack/react-router"
import { siteName } from "@/lib/site"
import { cn } from "@/lib/utils"

interface LogoProps {
  variant?: "full" | "icon" | "responsive"
  className?: string
  asLink?: boolean
  to?: "/" | "/dashboard"
}

export function Logo({
  variant = "full",
  className,
  asLink = true,
  to = "/",
}: LogoProps) {
  const initials = siteName
    .split(/\s+/)
    .slice(0, 2)
    .map((word) => word[0])
    .join("")
  const content = (
    <span
      className={cn(
        "inline-flex max-w-full items-center gap-2 font-semibold tracking-tight",
        className,
      )}
    >
      <span
        aria-hidden="true"
        className={cn(
          "shrink-0 border border-current px-1 text-xs leading-5",
          variant === "full" && "hidden sm:inline",
        )}
      >
        {initials}
      </span>
      <span
        className={
          variant === "icon"
            ? "sr-only"
            : variant === "responsive"
              ? "group-data-[collapsible=icon]:sr-only"
              : undefined
        }
      >
        {siteName}
      </span>
    </span>
  )
  return asLink ? <Link to={to}>{content}</Link> : content
}
