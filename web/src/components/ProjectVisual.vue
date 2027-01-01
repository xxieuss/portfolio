<script setup lang="ts">
import type { Project } from '@/types'

defineProps<{ project: Project }>()
</script>

<template>
  <div class="frame" :class="project.frame">
    <div v-if="project.frame === 'window'" class="toolbar">
      <span></span><span></span><span></span><span></span>
    </div>
    <img
      v-if="project.cover?.src"
      :src="project.cover.src"
      :srcset="project.cover.srcset ?? undefined"
      sizes="(max-width: 760px) 100vw, 960px"
      :alt="project.cover.alt"
      :width="project.cover.width"
      :height="project.cover.height"
      loading="lazy"
    />
    <template v-else>
      <svg v-if="project.frame === 'board'" class="art" viewBox="0 0 820 528" aria-hidden="true">
        <rect x="1" y="196" width="168" height="112" rx="24" />
        <rect x="300" y="40" width="200" height="112" rx="24" />
        <rect x="300" y="376" width="200" height="112" rx="24" />
        <rect x="632" y="84" width="240" height="152" rx="24" />
        <rect x="632" y="332" width="240" height="112" rx="24" />
        <path
          d="M169 252h42a24 24 0 0 0 24-24V120a24 24 0 0 1 24-24h41M169 252h42a24 24 0 0 1 24 24v132a24 24 0 0 0 24 24h41M500 96h42a24 24 0 0 1 24 24v16a24 24 0 0 0 24 24h42M500 432h42a24 24 0 0 0 24-24v4a24 24 0 0 1 24-24h42M752 236v96"
        />
        <path
          class="pins"
          d="M169 252h.01M300 96h.01M300 432h.01M632 160h.01M632 388h.01M752 236h.01M752 332h.01"
        />
      </svg>
      <p v-if="project.cover" class="slot">
        <span>{{ project.cover.alt }}, {{ project.cover.width }} × {{ project.cover.height }}</span>
      </p>
    </template>
  </div>
</template>

<style scoped>
.frame {
  position: absolute;
}

.slot {
  display: grid;
  place-items: center;
  color: var(--muted);
  font-size: var(--t-cap);
  font-weight: 500;
  line-height: 1.5;
  text-align: center;
}

.window {
  top: calc(50% - 256px);
  left: 72px;
  display: flex;
  flex-direction: column;
  width: 960px;
  height: 600px;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: var(--r-card);
  background: linear-gradient(150deg, #1e1e1e, #0c0c0c 42%, #050505);
  box-shadow:
    0 0 140px rgb(255 255 255 / 0.09),
    -1px -1px 0 rgb(255 255 255 / 0.5);
  transform: rotateY(-19deg) rotateX(7deg) rotateZ(1.5deg);
  transform-origin: left;
}

.window::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(
    118deg,
    rgb(255 255 255 / 0.17),
    rgb(255 255 255 / 0.05) 21%,
    transparent 21.4%,
    transparent 30%,
    rgb(255 255 255 / 0.05) 30.4%,
    rgb(255 255 255 / 0.02) 40%,
    transparent 40.4%
  );
}

.window img {
  flex: 1;
  width: 100%;
  min-height: 0;
  object-fit: cover;
}

.window .slot {
  flex: 1;
  padding-right: clamp(0px, 1800px - 125vw, 1030px - 50vw);
}

.toolbar {
  display: flex;
  flex: none;
  gap: var(--s-8);
  align-items: center;
  height: 48px;
  padding: 0 var(--s-24);
  border-bottom: 1px solid var(--line);
}

.toolbar span {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--muted);
  opacity: 0.5;
}

.toolbar span:last-child {
  width: 320px;
  height: 24px;
  margin-left: var(--s-16);
  border-radius: 12px;
  background: var(--line);
  opacity: 0.7;
}

.lens {
  top: calc(50% - 392px);
  left: 130px;
  width: 784px;
  height: 784px;
  padding: 88px;
  border-radius: 50%;
  background:
    conic-gradient(
      from 210deg,
      transparent,
      rgb(255 255 255 / 0.75) 34deg,
      rgb(255 255 255 / 0.12) 70deg,
      transparent 130deg,
      rgb(255 255 255 / 0.35) 176deg,
      rgb(255 255 255 / 0.02) 220deg,
      rgb(255 255 255 / 0.12) 300deg,
      transparent
    ),
    radial-gradient(#000 0 70%, #1a1a1a 78%, #0a0a0a 92%, #262626);
  box-shadow:
    inset 0 0 0 1px var(--line),
    0 0 120px rgb(255 255 255 / 0.08);
}

.lens::before {
  content: '';
  position: absolute;
  inset: 5px;
  border-radius: 50%;
  background: radial-gradient(
    #0a0a0a 0 77%,
    rgb(10 10 10 / 0.86) 82%,
    rgb(10 10 10 / 0.5) 94%,
    rgb(10 10 10 / 0.92)
  );
}

.lens::after {
  content: '';
  position: absolute;
  inset: 80px;
  border-radius: 50%;
  box-shadow:
    inset 0 0 0 3px var(--text),
    inset 0 0 30px rgb(255 255 255 / 0.28),
    0 0 26px rgb(255 255 255 / 0.35);
  mask-image: linear-gradient(140deg, #000, rgb(0 0 0 / 0.12) 46%, rgb(0 0 0 / 0.55));
}

.lens img,
.lens .slot {
  position: relative;
  width: 100%;
  height: 100%;
  border-radius: 50%;
}

.lens img {
  object-fit: cover;
}

.lens .slot {
  padding-right: clamp(0px, 2040px - 150vw, 826px - 50vw);
  background: radial-gradient(circle at 34% 26%, #2e2e2e, #121212 42%, #050505);
}

.board {
  inset: calc(50% - 320px) 0;
}

.board::before {
  content: '';
  position: absolute;
  inset: 0;
  background: radial-gradient(circle, rgb(255 255 255 / 0.28) 1.2px, transparent 1.6px);
  background-size: 32px 32px;
  mask-image: radial-gradient(75% 90% at 78% 50%, #000 30%, transparent);
}

.board img,
.board .slot {
  position: absolute;
  width: min(100%, 720px);
  height: 100%;
}

.board img {
  object-fit: contain;
}

.board .slot {
  padding-left: 200px;
}

.board .slot span {
  padding: var(--s-8) var(--s-16);
  border-radius: var(--r-small);
  background: var(--bg);
}

.art {
  position: absolute;
  top: 56px;
  left: 60px;
  width: 820px;
  overflow: visible;
  fill: var(--surface-1);
  stroke: var(--muted);
  stroke-width: 1.5;
  opacity: 0.7;
}

.art path {
  fill: none;
}

.art .pins {
  stroke: var(--text);
  stroke-width: 8;
  stroke-linecap: round;
}

@media (max-width: 760px) {
  .frame {
    --unit: clamp(0.65px, 100cqh / 316, 1px);
  }

  .window {
    top: var(--s-16);
    left: 0;
    width: calc(520 * var(--unit));
    height: calc(325 * var(--unit));
  }

  .toolbar {
    height: calc(32 * var(--unit));
    padding: 0 var(--s-16);
  }

  .toolbar span:last-child {
    width: calc(160 * var(--unit));
    height: 50%;
  }

  .lens {
    top: 0;
    left: var(--s-24);
    width: calc(400 * var(--unit));
    height: calc(400 * var(--unit));
    padding: calc(44 * var(--unit));
  }

  .lens::after {
    inset: calc(40 * var(--unit));
  }

  .board {
    inset: 0;
  }

  .art {
    top: 0;
    left: 0;
    width: calc(497 * var(--unit));
  }

  .window .slot {
    padding-right: max(0px, 520 * var(--unit) - 100vw + 30px);
  }

  .lens .slot {
    padding-right: 48px;
  }

  .board .slot {
    padding-left: 120px;
  }
}

@media (max-width: 760px) and (max-height: 760px) {
  .window .slot,
  .lens .slot {
    align-items: start;
    padding-top: var(--s-24);
  }

  .lens .slot {
    padding: 32px var(--s-24) 0;
  }
}
</style>
