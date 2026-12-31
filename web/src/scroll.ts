import { nextTick } from 'vue'

window.addEventListener('scrollend', () => {
  history.replaceState({ top: window.scrollY }, '')
})

export async function returnToPlace() {
  await nextTick()
  if (history.state) {
    window.scrollTo({ top: history.state.top, behavior: 'instant' })
  } else {
    document.getElementById(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' })
  }
}
