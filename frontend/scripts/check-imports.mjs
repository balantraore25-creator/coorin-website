/**
 * Liste d'un coup tous les imports cassés du frontend (fichiers et paquets introuvables),
 * au lieu d'une erreur Vite à la fois.
 *
 *   cd frontend && node scripts/check-imports.mjs
 */
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs"
import { dirname, join, relative, resolve } from "node:path"

const root = process.cwd()
const src = join(root, "src")

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name)
    if (statSync(full).isDirectory()) return name === "node_modules" ? [] : walk(full)
    return /\.(ts|tsx)$/.test(name) ? [full] : []
  })
}

const pkg = JSON.parse(readFileSync(join(root, "package.json"), "utf8"))
const declared = new Set([...Object.keys(pkg.dependencies ?? {}), ...Object.keys(pkg.devDependencies ?? {})])

const EXTENSIONS = ["", ".ts", ".tsx", ".d.ts", "/index.ts", "/index.tsx"]
const resolvesToFile = (base) =>
  EXTENSIONS.some((ext) => {
    const p = base + ext
    return existsSync(p) && statSync(p).isFile()
  })

const importRe = /(?:from|import)\s*\(?\s*["']([^"']+)["']/g
const missingFiles = new Map()
const missingPackages = new Map()
const add = (map, key, where) => map.set(key, [...(map.get(key) ?? []), where])

for (const file of walk(src)) {
  const text = readFileSync(file, "utf8")
  const lines = text.split("\n")
  for (const match of text.matchAll(importRe)) {
    const spec = match[1]
    const line = text.slice(0, match.index).split("\n").length
    const where = `${relative(root, file)}:${line}`

    if (spec.startsWith(".")) {
      if (!resolvesToFile(resolve(dirname(file), spec))) add(missingFiles, spec, where)
    } else if (spec.startsWith("@/")) {
      if (!resolvesToFile(join(src, spec.slice(2)))) add(missingFiles, spec, where)
    } else if (!spec.startsWith("node:") && !spec.startsWith("virtual:")) {
      const name = spec.startsWith("@") ? spec.split("/").slice(0, 2).join("/") : spec.split("/")[0]
      const installed = existsSync(join(root, "node_modules", name, "package.json"))
      if (!installed) add(missingPackages, name, `${where}${declared.has(name) ? "  (déclaré dans package.json : lance npm install)" : "  (absent de package.json)"}`)
    }
    void lines
  }
}

let problems = 0
if (missingFiles.size) {
  console.log("Fichiers introuvables :")
  for (const [spec, places] of missingFiles) {
    problems++
    console.log(`  ${spec}`)
    places.forEach((p) => console.log(`      importé par ${p}`))
  }
  console.log()
}
if (missingPackages.size) {
  console.log("Paquets non installés :")
  for (const [name, places] of missingPackages) {
    problems++
    console.log(`  ${name}`)
    places.slice(0, 3).forEach((p) => console.log(`      ${p}`))
  }
  console.log()
}
if (problems) {
  console.log(`${problems} problème(s) d'import.`)
  process.exit(1)
}
console.log("Tous les imports du frontend sont résolus.")
