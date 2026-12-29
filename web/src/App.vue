<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getProjects, getSettings } from '@/api'
import AboutSection from '@/components/AboutSection.vue'
import HeroSection from '@/components/HeroSection.vue'
import ProjectsSection from '@/components/ProjectsSection.vue'
import SiteMenu from '@/components/SiteMenu.vue'
import SkillsSection from '@/components/SkillsSection.vue'
import type { Project, Settings } from '@/types'

const settings = ref<Settings>()
const projects = ref<Project[]>([])

onMounted(async () => {
  projects.value = await getProjects()
  settings.value = await getSettings()
})
</script>

<template>
  <SiteMenu />
  <main v-if="settings">
    <HeroSection :settings="settings" />
    <AboutSection :path="settings.profile.path" />
    <SkillsSection :skills="settings.skills" />
    <ProjectsSection :projects="projects.filter((project) => project.featured)" />
  </main>
</template>
