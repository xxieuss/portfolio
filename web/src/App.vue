<template>
  <main class="page">
    <h1>Anna Kondriuk</h1>
    <p>DevOps engineer &amp; front-end developer</p>
  </main>
</template>

<style scoped>
.page {
  display: grid;
  place-content: center;
  justify-items: center;
  gap: var(--s-16);
  min-height: 100svh;
  padding: var(--s-24);
  text-align: center;
}

h1 {
  font: 900 var(--t-section) / 0.9 var(--head);
  text-transform: uppercase;
}

p {
  color: var(--muted);
}
</style>
