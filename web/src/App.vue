<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getSettings } from '@/api'
import type { Settings } from '@/types'
import SiteMenu from '@/components/SiteMenu.vue'

const settings = ref<Settings>()

onMounted(async () => {
  settings.value = await getSettings()
})
</script>

<template>
  <SiteMenu />
  <main v-if="settings" class="page">
    <h1>{{ settings.profile.name }}</h1>
    <p>{{ settings.profile.role }}</p>
  </main>
</template>

<style scoped>
.page {
  display: grid;
  place-content: center;
  justify-items: center;
  gap: var(--s-16);
  min-height: 100svh;
  padding: var(--s-24);
  text-align: center;
}

h1 {
  font: 900 var(--t-section) / 0.9 var(--head);
  text-transform: uppercase;
}

p {
  color: var(--muted);
}
</style>
