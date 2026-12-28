<script setup lang="ts">
import { ref } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { t } from '@/i18n'
import type { Skill } from '@/types'

defineProps<{ skills: Skill[] }>()

const open = ref(0)

function hover(event: PointerEvent, index: number) {
  if (event.pointerType === 'mouse') open.value = index
}
</script>

<template>
  <section id="skills" class="skills wrap" aria-labelledby="skills-title">
    <h2 id="skills-title" class="t-section">
      <s aria-hidden="true">{{ t.skills.crossed }}</s> {{ t.skills.title }}
    </h2>
    <ul class="strips">
      <li
        v-for="(skill, index) in skills"
        :key="skill.title"
        class="strip"
        :class="{ open: index === open }"
        @pointerenter="hover($event, index)"
      >
        <button
          type="button"
          class="head"
          :aria-expanded="index === open"
          :aria-controls="`skill-${index}`"
          @click="open = index"
        >
          <span class="name">{{ skill.title }}</span>
          <AppIcon class="icon" :name="skill.icon" />
        </button>
        <div :id="`skill-${index}`" class="body">
          <p>{{ skill.text }}</p>
          <a v-if="skill.link?.url" class="link" :href="skill.link.url">{{ skill.link.title }}</a>
          <span v-else-if="skill.link" class="link">{{ skill.link.title }}</span>
        </div>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.skills {
  margin-block: var(--s-section);
}

h2 {
  text-align: center;
  text-wrap: balance;
}

s {
  position: relative;
  margin-right: 0.12em;
  color: var(--muted);
  text-decoration: none;
}

s::after {
  content: '';
  position: absolute;
  top: 0.45em;
  right: -0.1em;
  left: -0.1em;
  height: 0.05em;
  background: currentColor;
  box-shadow: 0 0 0 0.035em var(--bg);
}

.strips {
  --rail: clamp(64px, (100vw - 608px) / 5, 92px);

  display: flex;
  justify-content: center;
  gap: var(--s-16);
  margin-top: var(--s-64);
}

.strip {
  position: relative;
  flex: 0 1 var(--rail);
  min-width: var(--rail);
  height: 440px;
  overflow: hidden;
  border-radius: var(--r-card);
  background: linear-gradient(var(--surface-2), var(--surface-1));
  transition: flex-basis var(--dur) var(--ease);
}

.strip.open {
  flex-basis: 480px;
}

.strip::before {
  content: '';
  position: absolute;
  inset: 0;
  background: var(--glare);
}

.head {
  position: absolute;
  inset: 0;
  border-radius: inherit;
}

.head:focus-visible {
  outline-offset: -6px;
}

.name {
  position: absolute;
  top: var(--s-24);
  left: calc(var(--rail) / 2 - 15px);
  font-weight: 600;
  white-space: nowrap;
  writing-mode: vertical-rl;
}

.icon {
  position: absolute;
  bottom: 34px;
  left: calc(var(--rail) / 2 - 12px);
}

.body {
  position: absolute;
  bottom: var(--s-24);
  left: calc(var(--rail) / 2 - 12px);
  width: min(406px, 100vw - 508px);
  padding-bottom: 60px;
  opacity: 0;
  visibility: hidden;
}

.open .body {
  opacity: 1;
  visibility: visible;
  transition:
    opacity 200ms linear 300ms,
    visibility 0s 300ms;
}

.link {
  position: absolute;
  bottom: 0;
  left: 40px;
  font-weight: 600;
  line-height: 44px;
}

span.link {
  color: var(--muted);
}

a.link:hover {
  text-decoration: underline;
  text-underline-offset: 4px;
}

.strip:nth-child(6n + 1) {
  --glare: radial-gradient(85% 44% at 70% 108%, #8c8c8c, #8c8c8c6b 45%, #8c8c8c00);
}

.strip:nth-child(6n + 2) {
  --glare: radial-gradient(120% 38% at 20% -4%, #4a4a4a, #4a4a4a80 45%, #4a4a4a00);
}

.strip:nth-child(6n + 3) {
  --glare: radial-gradient(70% 30% at 100% 62%, #2e2e2e, #2e2e2e00);
}

.strip:nth-child(6n + 4) {
  --glare: radial-gradient(260% 13% at 90% 45%, #8c8c8c, #8c8c8c80 40%, #8c8c8c00);
}

.strip:nth-child(6n + 5) {
  --glare: radial-gradient(100% 26% at 30% 100%, #1f1f1f, #1f1f1f00);
}

.strip:nth-child(6n + 6) {
  --glare: radial-gradient(52% 34% at 108% 40%, #6e6e6e, #6e6e6e73 45%, #6e6e6e00);
}

@media (max-width: 760px) {
  .strips {
    flex-direction: column;
    margin-top: var(--s-40);
  }

  .strip {
    flex: none;
    height: 72px;
    transition: height var(--dur) var(--ease);
  }

  .strip.open {
    flex-basis: auto;
    height: 260px;
  }

  .name {
    top: 23px;
    left: 64px;
    writing-mode: horizontal-tb;
  }

  .icon {
    top: var(--s-24);
    left: var(--s-24);
  }

  .body {
    right: var(--s-24);
    bottom: var(--s-16);
    left: var(--s-24);
    width: auto;
  }

  .link {
    left: 0;
  }

  .strip:nth-child(6n + 1) {
    --glare: radial-gradient(70% 90% at 96% 104%, #8c8c8c, #8c8c8c66 40%, #8c8c8c00);
  }

  .strip:nth-child(6n + 2) {
    --glare: radial-gradient(60% 130% at 88% -20%, #4a4a4a, #4a4a4a00);
  }

  .strip:nth-child(6n + 3) {
    --glare: radial-gradient(40% 120% at 104% 70%, #2e2e2e, #2e2e2e00);
  }

  .strip:nth-child(6n + 4) {
    --glare: radial-gradient(46% 90% at 82% 50%, #7a7a7a, #7a7a7a00);
  }

  .strip:nth-child(6n + 5) {
    --glare: radial-gradient(60% 100% at 70% 120%, #1f1f1f, #1f1f1f00);
  }

  .strip:nth-child(6n + 6) {
    --glare: radial-gradient(38% 140% at 106% 30%, #6e6e6e, #6e6e6e00);
  }
}
</style>
