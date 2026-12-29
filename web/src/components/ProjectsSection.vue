<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, useTemplateRef } from 'vue'
import ProjectText from '@/components/ProjectText.vue'
import ProjectVisual from '@/components/ProjectVisual.vue'
import { t } from '@/i18n'
import type { Project } from '@/types'

const { projects } = defineProps<{ projects: Project[] }>()

const section = useTemplateRef('section')
const deck = useTemplateRef('deck')
const progress = ref(0)
const current = computed(() => Math.min(Math.floor(progress.value), projects.length - 1))

function update() {
  if (!section.value || !deck.value) return
  const way = section.value.offsetHeight - deck.value.offsetHeight
  progress.value = (deck.value.offsetTop / way) * projects.length
}

function fill(index: number) {
  return Math.min(Math.max(progress.value - index, 0), 1)
}

onMounted(() => {
  update()
  window.addEventListener('scroll', update, { passive: true })
  window.addEventListener('resize', update)
})

onUnmounted(() => {
  window.removeEventListener('scroll', update)
  window.removeEventListener('resize', update)
})
</script>

<template>
  <section
    id="projects"
    ref="section"
    class="projects"
    :aria-label="t.projects.title"
    :style="{ '--count': projects.length }"
  >
    <span
      v-for="(project, index) in projects"
      :id="project.slug"
      :key="project.slug"
      class="stop"
      :style="{ '--index': index }"
    ></span>

    <div ref="deck" class="deck">
      <div class="visuals">
        <div
          v-for="(project, index) in projects"
          :key="project.slug"
          class="visual"
          :class="{ past: index < current, next: index > current }"
        >
          <ProjectVisual :project="project" />
        </div>
      </div>

      <div class="texts wrap">
        <div class="number" aria-hidden="true">
          <span>0</span>
          <span class="digits" :style="{ '--index': current }">
            <span v-for="(project, index) in projects" :key="project.slug">{{ index + 1 }}</span>
          </span>
        </div>
        <div class="slides">
          <ProjectText
            v-for="(project, index) in projects"
            :key="project.slug"
            class="slide"
            :class="{ past: index < current, next: index > current }"
            :project="project"
          />
        </div>
      </div>

      <nav class="nav wrap" :aria-label="t.projects.choose">
        <a
          v-for="(project, index) in projects"
          :key="project.slug"
          :href="`#${project.slug}`"
          :aria-current="index === current"
          :style="{ '--fill': fill(index) }"
        >
          <span>0{{ index + 1 }}</span>
          {{ project.title }}
        </a>
      </nav>
    </div>
  </section>
</template>

<style scoped>
.projects {
  --height: max(100svh, 600px);
  --info: 224px;

  position: relative;
  height: calc(var(--height) + 70svh * var(--count));
  margin-block: var(--s-section);
  scroll-margin-top: -112px;
}

.stop {
  position: absolute;
  top: calc(var(--height) - 100svh + 70svh * var(--index) + 4px);
  scroll-margin-top: -112px;
}

.deck {
  position: sticky;
  top: calc(100svh - var(--height));
  display: grid;
  grid-template-rows: minmax(0, 1fr) auto;
  height: var(--height);
  overflow: hidden;
}

.deck::before {
  content: '';
  grid-area: 1 / 1 / -2;
  width: min(1200px, 100% - 48px);
  margin-inline: auto;
  border-left: 1px solid var(--muted);
}

.visuals {
  position: relative;
  grid-area: 1 / 1;
  overflow: hidden;
  mask-image: linear-gradient(#000 calc(100% - 160px), transparent);
}

.visual {
  position: absolute;
  inset: 0 0 0 50%;
  perspective: 1800px;
  transition:
    transform var(--dur-slide) var(--ease),
    visibility 0s;
}

.visual.next,
.visual.past {
  visibility: hidden;
  transition-delay: 0s, var(--dur-slide);
}

.visual.next {
  transform: translateY(110%);
}

.visual.past {
  transform: translateY(-110%);
}

.texts {
  position: relative;
  grid-area: 1 / 1;
  display: grid;
  align-content: center;
  padding-top: 72px;
}

.number {
  display: flex;
  width: min(600px, 50vw + 72px);
  height: 0.514em;
  margin-left: -40px;
  padding-left: 80px;
  overflow: hidden;
  border-bottom: 1px solid var(--muted);
  font: 900 var(--t-giant) / 0.9 var(--head);
}

.number > span {
  margin-top: -0.036em;
}

.digits {
  transform: translateY(calc(var(--index) * -0.9em));
  transition: transform var(--dur-slide) var(--ease);
}

.digits span {
  display: block;
}

.slides {
  display: grid;
  grid-template-rows: minmax(var(--info), auto) auto;
}

.slides::before {
  content: '';
  grid-area: 2 / 1;
  align-self: start;
  width: min(600px, 50vw + 72px);
  margin-left: -40px;
  border-top: 1px solid var(--muted);
}

.slide {
  display: grid;
  grid-area: 1 / 1 / 3;
  grid-template-rows: subgrid;
  transition:
    opacity 300ms linear 200ms,
    transform var(--dur) var(--ease) 160ms;
}

.slide.next,
.slide.past {
  opacity: 0;
  transition:
    opacity 200ms linear,
    transform var(--dur) var(--ease);
}

.slide.next {
  transform: translateY(40px);
}

.slide.past {
  transform: translateY(-40px);
}

.nav {
  display: grid;
  grid-template-columns: repeat(var(--count), minmax(0, 1fr));
  gap: var(--s-8);
  margin-bottom: var(--s-16);
}

.nav a {
  position: relative;
  display: flex;
  gap: var(--s-8);
  align-items: center;
  min-height: 72px;
  padding-bottom: var(--s-8);
  color: var(--muted);
  font-size: var(--t-cap);
  font-weight: 600;
  line-height: 1.5;
  transition: color var(--dur) var(--ease);
}

.nav a:hover,
.nav a[aria-current='true'] {
  color: var(--text);
}

.nav a::before,
.nav a::after {
  content: '';
  position: absolute;
  inset: 0 0 auto;
  height: 2px;
  background: var(--line);
}

.nav a::after {
  background: var(--text);
  transform: scaleX(var(--fill));
  transform-origin: left;
}

@media (min-width: 761px) and (max-height: 720px) {
  .projects {
    --height: max(100svh, 540px);
    --info: 208px;
  }

  .number {
    height: clamp(96px, 16svh, 112px);
  }

  .nav {
    margin-bottom: var(--s-8);
  }

  .nav a {
    min-height: 64px;
  }
}

@media (max-width: 760px) {
  .projects {
    --height: max(100svh, 560px);
  }

  .deck {
    grid-template-rows: auto minmax(0, 1fr) auto;
  }

  .visuals {
    grid-area: 2 / 1;
    container-type: size;
    mask-image: linear-gradient(transparent, #000 24px, #000 80%, transparent);
  }

  .visual {
    left: 48px;
  }

  .texts {
    padding: 96px 0 11px;
  }

  .number {
    width: calc(100% + 24px);
    height: 0.538em;
    margin-left: -24px;
    padding-left: var(--s-40);
  }

  .slides::before {
    width: calc(100% + 24px);
    margin-left: -24px;
  }

  .nav {
    margin-bottom: var(--s-8);
  }

  .nav a {
    min-height: 64px;
  }

  .nav span {
    display: none;
  }
}

@media (max-width: 760px) and (max-height: 760px) {
  .projects {
    --info: 0px;
  }

  .texts {
    padding-top: 88px;
  }
}
</style>
