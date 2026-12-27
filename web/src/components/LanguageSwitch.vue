<script setup lang="ts">
import { language, languages, t } from '@/i18n'
</script>

<template>
  <div v-if="languages.length > 1" class="languages" role="group" :aria-label="t.language">
    <template v-for="({ code, label }, index) in languages" :key="code">
      <span v-if="index" aria-hidden="true">/</span>
      <button type="button" :aria-pressed="code === language" @click="language = code">
        {{ label }}
      </button>
    </template>
  </div>
</template>

<style scoped>
.languages {
  display: flex;
  align-items: center;
  color: var(--muted);
}

button {
  min-width: 40px;
  min-height: 48px;
  text-align: center;
}

button:hover,
button[aria-pressed='true'] {
  color: var(--text);
}
</style>
