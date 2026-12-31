<script setup lang="ts">
import AppIcon from '@/components/AppIcon.vue'
import { t } from '@/i18n'
import type { Project } from '@/types'

defineProps<{ project: Project }>()
</script>

<template>
  <article>
    <div class="info">
      <h2 class="t-card">{{ project.title }}</h2>
      <p>{{ project.summary }}</p>
      <p v-if="project.status" class="status">
        <AppIcon v-if="project.status.icon" :name="project.status.icon" />{{ project.status.title }}
      </p>
    </div>
    <div class="roles">
      <span>{{ t.projects.role }}</span>
      <ul>
        <li v-for="role in project.roles" :key="role.title">
          <AppIcon v-if="role.icon" :name="role.icon" />{{ role.title }}
        </li>
      </ul>
    </div>
  </article>
</template>

<style scoped>
.info {
  display: grid;
  gap: var(--s-16);
  align-content: start;
  width: min(520px, 50vw);
  padding: var(--s-24) 0 var(--s-16) var(--s-40);
}

.status {
  display: flex;
  gap: var(--s-8);
  align-items: center;
  font-size: var(--t-cap);
  font-weight: 600;
}

.roles {
  display: flex;
  gap: var(--s-40);
  align-items: flex-start;
  padding: var(--s-24) 0 0 var(--s-40);
  font-size: var(--t-cap);
  line-height: 1.5;
}

.roles > span {
  flex: none;
  padding-top: var(--s-16);
  color: var(--muted);
}

ul {
  display: flex;
  gap: var(--s-40);
}

li {
  display: grid;
  gap: var(--s-8);
  justify-items: center;
  text-align: center;
}

@media (max-width: 760px) {
  .info {
    width: auto;
    padding-left: var(--s-16);
  }

  .roles,
  ul {
    gap: clamp(8px, 10.7vw - 26px, 16px);
  }

  .roles {
    padding: var(--s-16) 0 0 var(--s-16);
  }

  .roles > span {
    padding-top: 4px;
  }
}
</style>
