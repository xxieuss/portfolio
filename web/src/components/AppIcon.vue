<script setup lang="ts">
const paths: Record<string, string> = {
  close: 'M6 6l12 12M18 6 6 18',
  code: 'm8 7-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14',
  cube: 'M12 2.5 20.5 7v10L12 21.5 3.5 17V7zM3.5 7l8.5 4.7L20.5 7M12 11.7v9.8',
  gamepad:
    'M6.5 12h4M8.5 10v4M15 13.2h.01M18 10.8h.01M17.3 5H6.7a4 4 0 0 0-4 3.6C2.6 9.4 2 14.5 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.4-1.4a2 2 0 0 1 1.4-.6h4.4a2 2 0 0 1 1.4.6L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.5-.6-6.6-.7-7.4a4 4 0 0 0-4-3.6z',
  menu: 'M4 9h16M4 15h16',
  next: 'M6 6v12l9-6zM18 6v12',
  orbit:
    'M14.5 12a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0zM20.83 7.3A10 4.5-28 1 1 3.17 16.7 10 4.5-28 0 1 20.83 7.3zM20.9 6.2a1.3 1.3 0 1 1-2.6 0 1.3 1.3 0 0 1 2.6 0z',
  pause: 'M8.25 5.25h1.5v13.5h-1.5zM14.25 5.25h1.5v13.5h-1.5z',
  pen: 'M12 19l7-7 3 3-7 7zM18 13l-1.5-7.5L2 2l3.5 14.5L13 18zM2 2l7.6 7.6M13 11a2 2 0 1 1-4 0 2 2 0 0 1 4 0z',
  play: 'M8 5v14l11-7z',
  previous: 'M18 6v12l-9-6zM6 6v12',
  server:
    'M5 4h14a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM5 13h14a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2zM7 7.5h.01M7 16.5h.01M11 7.5h6M11 16.5h6',
}

defineProps<{ name: string }>()
</script>

<template>
  <svg viewBox="0 0 24 24" aria-hidden="true"><path :d="paths[name]" /></svg>
</template>

<style scoped>
svg {
  flex: none;
  width: 24px;
  height: 24px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.5;
  stroke-linecap: round;
  stroke-linejoin: round;
}
</style>
