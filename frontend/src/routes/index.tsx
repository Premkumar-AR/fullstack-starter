import { createFileRoute, Link } from "@tanstack/react-router"
import { Footer } from "@/components/Common/Footer"
import { Logo } from "@/components/Common/Logo"
import { courtyard } from "@/demos/manifest"
import { loadPublicOrigin } from "@/lib/public-loader"
import { publicHead } from "@/lib/seo"
import { homeDescription, siteName } from "@/lib/site"
import project from "@/project.json" with { type: "json" }
import "@/public-pages.css"

export const Route = createFileRoute("/")({
  loader: () => loadPublicOrigin(),
  head: ({ loaderData }) =>
    loaderData
      ? publicHead({
          title: siteName,
          description: homeDescription,
          url: new URL("/", loaderData).href,
          indexable: true,
          website: true,
        })
      : {},
  component: Landing,
})

function Landing() {
  return (
    <div className="studio">
      <header className="studio-header">
        <Logo />
        <nav aria-label="Account" className="studio-nav">
          <Link to="/login">Log In</Link>
          <Link to="/signup">Sign Up</Link>
        </nav>
      </header>
      <main className="studio-main">
        <section className="studio-hero">
          <div className="studio-intro">
            <h1>{siteName}</h1>
            <p>{homeDescription}</p>
            <Link to="/dashboard" className="studio-button">
              Get Started <span aria-hidden="true">↗</span>
            </Link>
          </div>
          <figure className="studio-figure">
            <img
              src="/og/starter.png"
              width="1200"
              height="630"
              alt="Three isometric layers represent the browser, API and database."
            />
            <figcaption>
              System overview <span>Browser / API / Database</span>
            </figcaption>
          </figure>
        </section>
        <section aria-label={`Explore ${siteName}`} className="studio-index">
          {project.demoIntegration && courtyard.visibility === "public" && (
            <Link to="/architecture">
              <span>Architecture sketchbook</span>
              <strong>
                {courtyard.name} <span aria-hidden="true">↗</span>
              </strong>
            </Link>
          )}
          <a href="/api/v1/docs">
            <span>Django Ninja</span>
            <strong>
              API reference <span aria-hidden="true">↗</span>
            </strong>
          </a>
        </section>
      </main>
      <Footer />
    </div>
  )
}
