<script setup lang="ts">
import { computed, onUnmounted, ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { t } from '@/i18n'
import type { Chapter } from '@/types'

const { path } = defineProps<{ path: Chapter[] }>()

const now = path.findIndex((chapter) => chapter.now)
const active = ref(Math.max(now, 0))
const thumb = computed(() => place(active.value === now ? now + 0.5 : active.value))

const playing = ref(false)
let timer = 0

function place(position: number) {
  return `${Math.min(position / (path.length - 1), 1) * 100}%`
}

function stop() {
  window.clearInterval(timer)
  playing.value = false
}

function select(index: number) {
  stop()
  active.value = Math.min(Math.max(index, 0), path.length - 1)
}

function play() {
  active.value = 0
  playing.value = true
  timer = window.setInterval(() => {
    if (active.value === path.length - 1) stop()
    else active.value += 1
  }, 3000)
}

onUnmounted(stop)
</script>

<template>
  <div class="player" role="group" :aria-label="t.about.path">
    <div class="bar">
      <div class="controls">
        <button type="button" :aria-label="t.about.previous" @click="select(active - 1)">
          <AppIcon name="previous" />
        </button>
        <button
          type="button"
          :aria-label="playing ? t.about.pause : t.about.play"
          @click="playing ? stop() : play()"
        >
          <AppIcon class="solid" :name="playing ? 'pause' : 'play'" />
        </button>
        <button type="button" :aria-label="t.about.next" @click="select(active + 1)">
          <AppIcon name="next" />
        </button>
      </div>
      <div class="track">
        <span class="fill" :style="{ width: thumb }"></span>
        <button
          v-for="(chapter, index) in path"
          :key="chapter.title"
          type="button"
          class="step"
          :style="{ left: place(index) }"
          :aria-pressed="index === active"
          @click="select(index)"
        >
          {{ chapter.title }}
        </button>
        <span class="thumb" :style="{ left: thumb }"></span>
      </div>
    </div>
    <p class="chapter" aria-live="polite">{{ path[active]?.text }}</p>
  </div>
</template>

<style scoped>
.player {
  width: min(800px, 100% - 48px);
  margin-inline: auto;
}

.bar {
  display: flex;
  align-items: flex-start;
  gap: var(--s-40);
}

.controls {
  display: flex;
  margin-top: -20px;
}

.controls button {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 50%;
}

.controls button:hover {
  background: var(--surface-2);
}

.solid {
  fill: currentColor;
}

.track {
  position: relative;
  flex: 1;
  height: 72px;
}

.track::before,
.fill {
  content: '';
  position: absolute;
  top: 2px;
  left: 0;
  width: 100%;
  height: 4px;
  border-radius: 2px;
  background: var(--line);
}

.fill {
  background: var(--text);
  transition: width var(--dur) var(--ease);
}

.thumb {
  position: absolute;
  top: -4px;
  width: 16px;
  height: 16px;
  margin-left: -8px;
  border-radius: 50%;
  background: var(--text);
  box-shadow:
    0 0 0 6px var(--bg),
    0 0 24px rgb(255 255 255 / 0.55);
  transition: left var(--dur) var(--ease);
}

.step {
  position: absolute;
  top: -12px;
  height: 72px;
  padding-top: 40px;
  color: var(--muted);
  font-size: var(--t-cap);
  font-weight: 600;
  line-height: 1;
  white-space: nowrap;
  transform: translateX(-50%);
  transition: color var(--dur) var(--ease);
}

.step::before {
  content: '';
  position: absolute;
  top: 10px;
  left: calc(50% - 6px);
  width: 12px;
  height: 12px;
  border: 2px solid currentColor;
  border-radius: 50%;
  background: var(--bg);
  transition: background var(--dur) var(--ease);
}

.step:first-of-type {
  transform: none;
}

.step:first-of-type::before {
  left: 0;
}

.step:last-of-type {
  transform: translateX(-100%);
}

.step:last-of-type::before {
  left: calc(100% - 12px);
}

.step:hover,
.step[aria-pressed='true'] {
  color: var(--text);
}

.step[aria-pressed='true']::before {
  background: currentColor;
}

.chapter {
  min-height: 58px;
  margin-top: var(--s-16);
  text-align: center;
}

@media (max-width: 760px) {
  .bar {
    flex-direction: column;
    align-items: stretch;
    gap: 32px;
  }

  .controls {
    justify-content: center;
    margin: 0;
  }

  .track {
    flex: none;
  }

  .step {
    font-size: min(var(--t-cap), 4vw);
  }

  .chapter {
    min-height: 78px;
  }
}
</style>
