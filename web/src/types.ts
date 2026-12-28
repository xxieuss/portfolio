export interface Image {
  src: string
  alt: string
  width: number
  height: number
}

export interface Link {
  title: string
  url: string | null // null: only the title is shown
}

export interface Chapter {
  title: string
  text: string
  now?: boolean
}

export interface Skill {
  icon: string
  title: string
  text: string
  link: Link | null
}

export interface Settings {
  profile: {
    name: string
    role: string
    tagline: string
    path: Chapter[]
  }
  skills: Skill[]
  links: Link[]
}

export interface Project {
  slug: string
  title: string
  summary: string
  status: string
  roles: string[]
  featured: boolean
  cover: Image | null
}
