<script setup lang="ts">
import { computed } from 'vue'
import { t } from '@/i18n'
import type { Settings } from '@/types'

const { settings } = defineProps<{ settings?: Settings }>()

const github = computed(() => settings?.links.find((link) => link.title === 'GitHub'))

function reload() {
  window.location.reload()
}
</script>

<template>
  <section id="top" class="hero" :aria-label="t.hero.title">
    <img class="waves" src="@/assets/waves.svg" alt="" width="1440" height="320" />

    <div class="scene">
      <div class="word" aria-hidden="true">
        KONDRIUK
        <picture>
          <source
            media="(max-width: 760px)"
            srcset="@/assets/ring-phone.avif"
            width="1520"
            height="1280"
          />
          <img class="ring" src="@/assets/ring.avif" alt="" width="3840" height="1800" />
        </picture>
      </div>
    </div>

    <div class="card glass wrap">
      <template v-if="settings">
        <div>
          <div class="who">
            <h1>{{ settings.profile.name }}</h1>
            <p>{{ settings.profile.role }}</p>
          </div>
          <p class="t-card">{{ settings.profile.tagline }}</p>
        </div>
        <div class="actions">
          <a class="btn btn-white" href="#projects">{{ t.hero.work }}</a>
          <a v-if="github?.url" class="btn btn-line" :href="github.url">{{ github.title }}</a>
        </div>
      </template>
      <template v-else>
        <div role="alert">
          <h1 class="who">{{ t.error.title }}</h1>
          <p class="t-card">{{ t.error.text }}</p>
        </div>
        <div class="actions">
          <button type="button" class="btn btn-white" @click="reload">{{ t.error.retry }}</button>
          <a class="btn btn-line" href="mailto:hello@kondriuk.me">{{ t.error.write }}</a>
        </div>
      </template>
    </div>
  </section>
</template>

<style scoped>
.hero {
  position: relative;
  isolation: isolate;
  display: grid;
  grid-template: minmax(0, 1fr) auto / minmax(0, 1fr);
  height: clamp(760px, 100svh, 900px);
  padding: 96px 0 var(--s-40);
  overflow: hidden;
}

.waves {
  position: absolute;
  z-index: -1;
  bottom: -40px;
  left: 0;
  width: 100%;
  max-width: none;
}

.scene {
  display: grid;
  place-items: center;
  padding-bottom: 136px;
}

.word {
  position: relative;
  font: 900 var(--t-giant) / 0.72 var(--head);
  white-space: nowrap;
}

.ring {
  position: absolute;
  z-index: -1;
  top: 50%;
  left: 50%;
  width: 6.857em;
  max-width: none;
  transform: translate(-50%, -38.67%);
}

.card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--s-40);
  padding: var(--s-24) var(--s-40);
  background: linear-gradient(var(--glass), var(--glass)), rgb(10 10 10 / 0.56);
}

.who {
  display: flex;
  flex-wrap: wrap;
  gap: 0 var(--s-16);
  margin-bottom: var(--s-8);
}

h1 {
  font: 600 var(--t-text) / 1.6 var(--sans);
}

.actions {
  display: flex;
  flex: none;
  gap: var(--s-16);
}

@media (min-width: 761px) and (max-height: 760px) {
  .hero {
    height: max(100svh, 540px);
    padding-bottom: var(--s-24);
  }

  .scene {
    padding-bottom: 88px;
  }

  .word {
    font-size: min(var(--t-giant), 36.8vh);
  }
}

@media (max-width: 760px) {
  .hero {
    height: clamp(640px, 100svh, 844px);
    padding: 88px 0 var(--s-24);
  }

  .waves {
    left: -220px;
    width: max(900px, 100% + 220px);
  }

  .scene {
    padding-bottom: 72px;
  }

  .word {
    letter-spacing: -0.03em;
  }

  .ring {
    width: 7.308em;
    transform: translate(-50%, -45.78%);
  }

  .card {
    flex-direction: column;
    align-items: stretch;
    gap: var(--s-24);
    padding: var(--s-24);
    border-radius: var(--r-card);
  }

  .actions {
    gap: var(--s-8);
  }

  .actions .btn {
    flex: 1;
    padding: 0 var(--s-8);
  }
}
</style>
