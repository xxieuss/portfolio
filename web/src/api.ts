import projects from '@/content/en/projects.json'
import settings from '@/content/en/settings.json'
import type { Project, Settings } from '@/types'

// For now the content comes from JSON files. Later only this file changes: it will ask /api.

export async function getSettings(): Promise<Settings> {
  return settings
}

export async function getProjects(): Promise<Project[]> {
  return projects
}
