<script setup lang="ts">
const paths = {
  close: 'M6 6l12 12M18 6 6 18',
  menu: 'M4 9h16M4 15h16',
  next: 'M6 6v12l9-6zM18 6v12',
  pause: 'M8.25 5.25h1.5v13.5h-1.5zM14.25 5.25h1.5v13.5h-1.5z',
  play: 'M8 5v14l11-7z',
  previous: 'M18 6v12l-9-6zM6 6v12',
}

defineProps<{ name: keyof typeof paths }>()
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
