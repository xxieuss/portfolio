<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getSettings } from '@/api'
import HeroSection from '@/components/HeroSection.vue'
import SiteMenu from '@/components/SiteMenu.vue'
import type { Settings } from '@/types'
import AboutSection from '@/components/AboutSection.vue'
import SkillsSection from '@/components/SkillsSection.vue'

const settings = ref<Settings>()

onMounted(async () => {
  settings.value = await getSettings()
})
</script>

<template>
  <SiteMenu />
  <main v-if="settings">
    <HeroSection :settings="settings" />
    <AboutSection :path="settings.profile.path" />
    <SkillsSection :skills="settings.skills" />
  </main>
</template>
