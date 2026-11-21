import { readdir, readFile } from "node:fs/promises"

const registry = Bun.YAML.parse(
  await readFile(new URL("../agent-skills/registry.yaml", import.meta.url), "utf8"),
)
const textFields = [
  "id", "name", "kind", "purpose", "license", "install_method", "source",
  "version_or_commit", "verification", "security_notes",
]
const listFields = ["triggers", "avoid_when", "supported_agents", "prerequisites"]
const kinds = ["skill", "test-tool", "component-resource", "runtime-library"]

function checkRegistry() {
  if (registry.schema_version !== 1 || !Array.isArray(registry.entries) || !registry.entries.length) {
    throw new Error("Expected schema_version 1 and a non-empty entries array")
  }
  const ids = new Set()
  for (const entry of registry.entries) {
    for (const field of textFields) {
      if (typeof entry[field] !== "string" || !entry[field].trim()) {
        throw new Error(`${entry.id}: expected text in ${field}`)
      }
    }
    for (const field of listFields) {
      const list = entry[field]
      if (!Array.isArray(list) || !list.length || list.some(v => typeof v !== "string" || !v.trim())) {
        throw new Error(`${entry.id}: expected a list of non-empty strings in ${field}`)
      }
    }
    if (!/^[a-z0-9-]+$/.test(entry.id) || ids.has(entry.id)) throw new Error(`Invalid or duplicate id: ${entry.id}`)
    ids.add(entry.id)
    if (!kinds.includes(entry.kind) || !Number.isSafeInteger(entry.priority) || entry.priority < 1) {
      throw new Error(`${entry.id}: invalid kind or priority`)
    }
    const link = /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/blob\/([a-f0-9]{40})\/.+/.exec(entry.source)
    if (!link || link[1] !== entry.version_or_commit) throw new Error(`${entry.id}: source must link to its pinned revision`)
  }
}

async function listProjectSkills() {
  const skills = new URL("../.agents/skills/", import.meta.url)
  const names = []
  for (const directory of await readdir(skills, { withFileTypes: true })) {
    if (!directory.isDirectory() && !directory.isSymbolicLink()) continue
    const file = Bun.file(new URL(`${directory.name}/SKILL.md`, skills))
    if (!(await file.exists())) continue
    const header = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/.exec(await file.text())
    const metadata = header && Bun.YAML.parse(header[1])
    if (typeof metadata?.name !== "string" || typeof metadata.description !== "string") {
      throw new Error(`${directory.name}/SKILL.md: invalid frontmatter`)
    }
    names.push(metadata.name)
  }
  if (!names.includes("select-ui-skill")) throw new Error("Missing project selector")
  return names.sort()
}

checkRegistry()
const [arg, ...extra] = process.argv.slice(2)
if (extra.length) throw new Error("Usage: bun scripts/agent-skills.mjs [id | --verify-links]")
if (!arg) {
  console.log(`Validated ${registry.entries.length} catalog entries. Project skills: ${(await listProjectSkills()).join(", ")}`)
} else if (arg === "--verify-links") {
  for (const entry of registry.entries) {
    const url = entry.source.replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/blob/", "/")
    const response = await fetch(url, { method: "HEAD", signal: AbortSignal.timeout(20000) })
    if (!response.ok) throw new Error(`${entry.id}: HTTP ${response.status} for ${url}`)
    console.log(`${entry.id}: HTTP ${response.status}`)
  }
} else {
  const entry = registry.entries.find(entry => entry.id === arg)
  if (!entry) throw new Error(`Unknown entry. Choose ${registry.entries.map(entry => entry.id).join(", ")}`)
  console.log(JSON.stringify(entry, null, 2))
}
