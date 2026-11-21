import { createFileRoute, Link, notFound } from "@tanstack/react-router"
import { courtyard } from "@/demos/manifest"
import { loadPublicOrigin } from "@/lib/public-loader"
import { demoHead } from "@/lib/seo"
import { siteName } from "@/lib/site"
import project from "@/project.json" with { type: "json" }
import "@/public-pages.css"

export const Route = createFileRoute("/architecture")({
  loader: () => {
    if (!project.demoIntegration || courtyard.visibility !== "public")
      throw notFound()
    return loadPublicOrigin()
  },
  head: ({ loaderData }) => (loaderData ? demoHead(courtyard, loaderData) : {}),
  component: CourtyardStudy,
})

const notes = [
  [
    "Open court",
    "The central garden brings daylight to the adjoining rooms. The open side of the plan keeps the garden visible from the entrance.",
  ],
  [
    "Covered gallery",
    "A narrow gallery follows the court. Its continuous roof gives the rooms a sheltered outdoor connection.",
  ],
  [
    "Screened terrace",
    "Repeated timber fins mark the terrace edge and break the afternoon light into bands of shade.",
  ],
]

function CourtyardStudy() {
  return (
    <div className="studio study">
      <header className="studio-header">
        <Link to="/" className="studio-home">
          <span aria-hidden="true">←</span> {siteName}
        </Link>
        <a href="#study-notes">Design notes</a>
      </header>
      <main className="studio-main">
        <header className="study-intro">
          <p>Architecture sketchbook</p>
          <h1>{courtyard.name}</h1>
          <p>
            A compact house opens around a garden. The drawing traces the
            relationship between enclosed rooms, a covered gallery and a timber
            screen.
          </p>
        </header>
        <figure className="studio-figure study-figure">
          <img
            src={courtyard.seo.og_image}
            width="1200"
            height="630"
            alt={courtyard.seo.image_alt}
          />
          <figcaption>
            Courtyard house <span>Concept drawing · Axonometric</span>
          </figcaption>
        </figure>
        <section
          id="study-notes"
          className="study-notes"
          aria-labelledby="notes-title"
        >
          <h2 id="notes-title">Design notes</h2>
          <div>
            {notes.map(([name, text]) => (
              <details key={name}>
                <summary>{name}</summary>
                <p>{text}</p>
              </details>
            ))}
          </div>
        </section>
      </main>
    </div>
  )
}
