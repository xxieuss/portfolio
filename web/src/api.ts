import { language } from '@/i18n'
import type { Project, Settings } from '@/types'

async function get<T>(name: string): Promise<T> {
  const response = await fetch(`/api/${name}?lang=${language.value}`, {
    signal: AbortSignal.timeout(10_000),
  })
  if (!response.ok) throw new Error(`/api/${name} answered ${response.status}`)
  return response.json()
}

export function getSettings() {
  return get<Settings>('settings')
}

export function getProjects() {
  return get<Project[]>('projects')
}
