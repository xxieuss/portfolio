<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getProjects, getSettings } from '@/api'
import AboutSection from '@/components/AboutSection.vue'
import ContactSection from '@/components/ContactSection.vue'
import HeroSection from '@/components/HeroSection.vue'
import ProjectsSection from '@/components/ProjectsSection.vue'
import SiteFooter from '@/components/SiteFooter.vue'
import SiteMenu from '@/components/SiteMenu.vue'
import SkillsSection from '@/components/SkillsSection.vue'
import { returnToPlace } from '@/scroll'
import type { Project, Settings } from '@/types'

const settings = ref<Settings>()
const projects = ref<Project[]>([])
const failed = ref(false)

onMounted(async () => {
  try {
    const [newSettings, newProjects] = await Promise.all([getSettings(), getProjects()])
    settings.value = newSettings
    projects.value = newProjects
    await returnToPlace()
  } catch (error) {
    console.error(error)
    failed.value = true
  }
})
</script>

<template>
  <template v-if="settings">
    <SiteMenu />
    <main>
      <HeroSection :settings="settings" />
      <AboutSection :avatar="settings.profile.avatar" :path="settings.profile.path" />
      <SkillsSection :skills="settings.skills" />
      <ProjectsSection :projects="projects.filter((project) => project.featured)" />
      <ContactSection :links="settings.links" />
    </main>
    <SiteFooter :name="settings.profile.name" />
  </template>
  <main v-else-if="failed">
    <HeroSection />
  </main>
</template>
