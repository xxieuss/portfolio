<script setup lang="ts">
import { useTemplateRef } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import LanguageSwitch from '@/components/LanguageSwitch.vue'
import { t } from '@/i18n'

const sections = ['about', 'skills', 'projects', 'contact'] as const

const sheet = useTemplateRef('sheet')
</script>

<template>
  <header class="menu glass">
    <a class="mark" href="#top" :aria-label="t.menu.toTop">AK</a>
    <nav class="links" :aria-label="t.menu.title">
      <a v-for="id in sections" :key="id" :href="`#${id}`">{{ t.menu[id] }}</a>
    </nav>
    <LanguageSwitch class="wide-only" />
    <a class="btn btn-white wide-only" href="#contact">{{ t.menu.hello }}</a>
    <button type="button" class="toggle" :aria-label="t.menu.open" @click="sheet?.showModal()">
      <AppIcon name="menu" />
    </button>
  </header>

  <dialog ref="sheet" class="sheet" :aria-label="t.menu.title">
    <div class="sheet-row">
      <span class="mark">AK</span>
      <button type="button" class="round" :aria-label="t.menu.close" @click="sheet?.close()">
        <AppIcon name="close" />
      </button>
    </div>
    <nav class="sheet-links" :aria-label="t.menu.title">
      <a v-for="id in sections" :key="id" :href="`#${id}`" @click="sheet?.close()">
        {{ t.menu[id] }}
      </a>
    </nav>
    <div class="sheet-row">
      <LanguageSwitch />
      <a class="btn btn-white" href="#contact" @click="sheet?.close()">{{ t.menu.hello }}</a>
    </div>
  </dialog>
</template>

<style scoped>
.menu {
  position: fixed;
  z-index: 10;
  top: var(--s-24);
  left: 50%;
  display: flex;
  align-items: center;
  gap: var(--s-24);
  padding: 8px 8px 8px 24px;
  border-radius: var(--r-pill);
  background: linear-gradient(var(--glass), var(--glass)), rgb(10 10 10 / 0.62);
  font-size: var(--t-cap);
  font-weight: 600;
  line-height: 1;
  transform: translateX(-50%);
}

.mark {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  font: 900 32px/1 var(--head);
  letter-spacing: -0.01em;
}

.links {
  display: flex;
}

.links a {
  display: inline-flex;
  align-items: center;
  min-height: 48px;
  padding: 0 var(--s-16);
  color: var(--muted);
  transition: color var(--dur) var(--ease);
}

.links a:hover,
.links a:focus-visible {
  color: var(--text);
}

.menu .btn {
  min-height: 48px;
}

.toggle {
  display: none;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: var(--text);
  color: var(--ink);
}

.sheet {
  flex-direction: column;
  justify-content: space-between;
  width: 100%;
  max-width: none;
  height: 100dvh;
  max-height: none;
  margin: 0;
  padding: var(--s-16) var(--s-24) var(--s-40);
  border: 0;
  background: var(--bg);
  color: var(--text);
}

.sheet[open] {
  display: flex;
}

.sheet-row {
  display: flex;
  align-items: center;
  font-size: var(--t-cap);
  font-weight: 600;
}

.sheet-row > :last-child {
  margin-left: auto;
}

.sheet-links a {
  display: block;
  padding: var(--s-16) 0;
  border-bottom: 1px solid var(--line);
  font: 900 var(--t-section) / 1 var(--head);
  text-transform: uppercase;
}

@media (max-width: 760px) {
  .menu {
    top: var(--s-16);
    right: var(--s-16);
    left: var(--s-16);
    justify-content: space-between;
    padding: 4px 4px 4px 24px;
    transform: none;
  }

  .links,
  .wide-only {
    display: none;
  }

  .toggle {
    display: grid;
  }
}
</style>
