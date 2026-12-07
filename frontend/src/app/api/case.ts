/**
 * Le backend FastAPI/Mongo répond en snake_case avec `_id`.
 * Le frontend travaille en camelCase avec `id`.
 * Ces helpers convertissent les clés une seule fois, dans apiSlice.
 */

const toCamel = (key: string): string =>
  key === "_id" ? "id" : key.replace(/_([a-z0-9])/g, (_, c: string) => c.toUpperCase())

const toSnake = (key: string): string =>
  key.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`)

const isPlainObject = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" &&
  value !== null &&
  Object.getPrototypeOf(value) === Object.prototype

const mapKeys = (value: unknown, fn: (key: string) => string): unknown => {
  if (Array.isArray(value)) return value.map((item) => mapKeys(item, fn))
  if (isPlainObject(value)) {
    return Object.fromEntries(
      Object.entries(value).map(([key, val]) => [fn(key), mapKeys(val, fn)])
    )
  }
  return value
}

export const camelizeKeys = (value: unknown): unknown => mapKeys(value, toCamel)
export const snakeizeKeys = (value: unknown): unknown => mapKeys(value, toSnake)
