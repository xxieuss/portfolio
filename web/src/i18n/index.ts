import { computed, ref, watchEffect } from 'vue'
import en from './en.json'

const messages = { en }

type Language = keyof typeof messages

export const languages = Object.entries(messages).map(([code, { label }]) => ({
  code: code as Language,
  label,
}))

export const language = ref<Language>('en')

export const t = computed(() => messages[language.value])

watchEffect(() => {
  document.documentElement.lang = language.value
})
