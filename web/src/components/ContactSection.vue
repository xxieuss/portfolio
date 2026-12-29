<script setup lang="ts">
import { onMounted, ref, useTemplateRef } from 'vue'
import AppIcon from '@/components/AppIcon.vue'
import { t } from '@/i18n'
import type { Link } from '@/types'

defineProps<{ links: Link[] }>()

const hello = useTemplateRef('hello')
const seen = ref(false)

onMounted(() => {
  if (!hello.value) return
  const observer = new IntersectionObserver(
    (entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return
      seen.value = true
      observer.disconnect()
    },
    { rootMargin: '0px 0px -20%' },
  )
  observer.observe(hello.value)
})
</script>

<template>
  <section id="contact" class="contact" aria-labelledby="contact-title">
    <div class="wrap">
      <div ref="hello" class="hello" :class="{ seen }">
        <h2 id="contact-title">{{ t.contact.title }}</h2>
        <img class="ball" src="@/assets/ball.svg" alt="" width="400" height="400" />
      </div>
      <ul class="links glass">
        <template v-for="link in links" :key="link.title">
          <li v-if="link.url">
            <a class="t-card" :href="link.url">
              {{ link.title }}
              <AppIcon class="arrow" name="out" />
            </a>
          </li>
        </template>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.contact {
  position: relative;
  z-index: 1;
  margin-top: var(--s-section);
  overflow-x: clip;
}

.hello {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: flex-end;
  padding-left: var(--s-40);
  font: 900 var(--t-giant) / 0.7 var(--head);
}

.hello::after {
  content: '';
  flex: 1;
  height: 1px;
  margin: 0 var(--s-40) -1px 0;
  background: linear-gradient(90deg, var(--text), transparent);
}

h2 {
  margin-bottom: -0.05em;
  font: inherit;
  text-transform: uppercase;
}

.ball {
  flex: none;
  width: 0.628em;
  max-width: none;
  margin: -0.157em -0.157em -0.157em -0.1em;
}

.links {
  padding: var(--s-40);
}

a {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 80px;
  border-bottom: 1px solid var(--line-glass);
  transition: border-color var(--dur) var(--ease);
}

a:hover {
  border-color: var(--text);
}

li:last-child a {
  border: 0;
}

.arrow {
  width: 32px;
  height: 32px;
  transition: transform var(--dur) var(--ease);
}

a:hover .arrow {
  transform: translate(4px, -4px);
}

@media (prefers-reduced-motion: no-preference) {
  .ball {
    transition: transform 1600ms var(--ease);
  }

  .hello:not(.seen) .ball {
    transform: translateX(70vw);
  }
}

@media (max-width: 760px) {
  .hello {
    padding-left: var(--s-24);
  }

  .hello::after {
    margin-right: var(--s-24);
  }

  .ball {
    width: 0.769em;
    margin: -0.192em -0.192em -0.192em -0.115em;
  }

  .links {
    padding: var(--s-24);
    border-radius: var(--r-card);
  }

  a {
    height: min(72px, 18.46vw);
  }
}
</style>
