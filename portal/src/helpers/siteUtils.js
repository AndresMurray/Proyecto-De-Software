// Helper utilities for site objects used across views/components

export function getCityName(ciudad) {
  if (!ciudad) return 'Ciudad no especificada'
  const match = String(ciudad).match(/nombre=([^,)]+)/)
  return match ? match[1] : 'Ciudad no especificada'
}

export function extractTagNames(site) {
  const tags = site.tags || site.tags_names || site.sitio_compuesto_por_tag || []
  if (!Array.isArray(tags)) return []
  return tags.map(t => (typeof t === 'string' ? t : (t.name || t.nombre || ''))).filter(Boolean)
}
