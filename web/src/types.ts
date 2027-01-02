export interface Image {
  src: string | null
  srcset: string | null
  alt: string
  width: number
  height: number
}

export interface Link {
  title: string
  url: string | null // null: only the title is shown
}

export interface Label {
  icon: string | null
  title: string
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
    avatar: Image | null
    path: Chapter[]
  }
  skills: Skill[]
  links: Link[]
}

export interface Project {
  slug: string
  title: string
  summary: string
  status: Label | null
  roles: Label[]
  featured: boolean
  frame: string | null
  cover: Image | null
}
