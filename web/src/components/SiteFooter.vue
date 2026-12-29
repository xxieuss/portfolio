<script setup lang="ts">
defineProps<{ name: string }>()
</script>

<template>
  <footer>
    <img class="waves" src="@/assets/waves.svg" alt="" width="1440" height="320" />
    <p>{{ name }}</p>
  </footer>
</template>

<style scoped>
footer {
  margin-top: -96px;
  overflow: hidden;
  container-type: inline-size;
}

.waves {
  width: 100%;
  max-width: none;
}

p {
  height: 7.8cqw;
  color: var(--bg);
  font: 900 18.1cqw / 0.9 var(--head);
  text-align: center;
  text-transform: uppercase;
  white-space: nowrap;
  -webkit-text-stroke: 3px var(--muted);
  paint-order: stroke fill;
}

@media (max-width: 760px) {
  footer {
    margin-top: -48px;
  }

  .waves {
    width: max(900px, 100% + 220px);
    margin-left: -220px;
  }
}
</style>
