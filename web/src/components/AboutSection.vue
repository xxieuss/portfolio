<script setup lang="ts">
import PathPlayer from '@/components/PathPlayer.vue'
import { t } from '@/i18n'
import type { Chapter, Image } from '@/types'

defineProps<{ avatar: Image | null; path: Chapter[] }>()
</script>

<template>
  <section id="about" class="about" aria-labelledby="about-title">
    <div class="panel">
      <img class="nebula" src="@/assets/nebula.avif" alt="" loading="lazy" />
      <div class="title">
        <p class="corners" aria-hidden="true">
          <span>{{ t.about.know }}</span>
          <span>{{ t.about.me }}</span>
        </p>
        <h2 id="about-title">{{ t.about.title }}</h2>
        <svg class="stroke" viewBox="0 0 460 24" aria-hidden="true">
          <path
            d="M3 11.5C60 7.5 150 4 246 4.5c86 .4 160 3 207 7.2 3.5.3 3.3 3.3.1 3.5-40 2.3-84-.4-140-.9-92-.8-196 1-300 6.7-8 .4-14-1.5-13.5-5 .3-2.3 1.5-4.3 3.4-4.5z"
          />
        </svg>
      </div>
      <svg class="notch" viewBox="0 0 268.4 101" aria-hidden="true">
        <path d="M0 0h268.4v1A40 40 0 0 0 230 29.6 100 100 0 0 1 38.4 29.6 40 40 0 0 0 0 1z" />
      </svg>
      <img
        v-if="avatar?.src"
        class="avatar"
        :src="avatar.src"
        :srcset="avatar.srcset ?? undefined"
        sizes="152px"
        alt=""
        loading="lazy"
      />
      <div v-else class="avatar" aria-hidden="true">AK</div>
    </div>

    <PathPlayer :path="path" />
  </section>
</template>

<style scoped>
.about {
  margin-top: var(--s-section);
}

.panel {
  --unit: min(1px, 100vw / 390);
  --corner: calc(40 * var(--unit));

  position: relative;
  isolation: isolate;
  display: grid;
  place-items: center;
  height: clamp(480px, 43.06vw, 720px);
  margin-bottom: calc(100 * var(--unit) + var(--s-64));
  padding-bottom: 88px;
  border-radius: 0 0 var(--corner) var(--corner);
  background: var(--panel);
  color: var(--ink);
}

.nebula {
  position: absolute;
  z-index: -1;
  inset: 0;
  width: 100%;
  height: 100%;
  border-radius: inherit;
  object-fit: cover;
  mix-blend-mode: multiply;
  opacity: 0.85;
  mask-image: radial-gradient(260px 200px at 50% 100%, transparent 50%, #000);
}

.title {
  width: min-content;
  text-transform: uppercase;
}

h2 {
  font: 900 var(--t-giant) / 0.72 var(--head);
}

.corners {
  display: flex;
  justify-content: space-between;
  margin-bottom: var(--s-8);
  padding: 0 4px;
  font: 900 var(--t-card) / 1 var(--head);
}

.stroke {
  display: block;
  width: 74%;
  margin: var(--s-24) auto 0;
}

.notch {
  position: absolute;
  top: calc(100% - 1px);
  left: 50%;
  width: calc(268.4 * var(--unit));
  fill: var(--panel);
  transform: translateX(-50%);
}

.avatar {
  position: absolute;
  top: 100%;
  left: 50%;
  display: grid;
  place-items: center;
  width: calc(152 * var(--unit));
  height: calc(152 * var(--unit));
  border-radius: 50%;
  background: var(--ink);
  color: var(--text);
  font: 900 calc(56 * var(--unit)) / 1 var(--head);
  transform: translate(-50%, -50%);
}

img.avatar {
  background: none;
  object-fit: cover;
}

@media (max-width: 760px) {
  .panel {
    height: min(460px, 102.56vw);
    margin-bottom: calc(100 * var(--unit) + var(--s-24));
    padding-bottom: 0;
  }

  .corners {
    margin-bottom: calc(8 * var(--unit));
    font-size: calc(16 * var(--unit));
    line-height: 1.5;
  }

  .stroke {
    margin-top: calc(16 * var(--unit));
  }
}
</style>
