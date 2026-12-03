<template>
  <section class="panel-card">
    <div v-if="eyebrow || title" class="panel-head">
      <span v-if="eyebrow" class="eyebrow">{{ eyebrow }}</span>
      <h3 v-if="title">{{ title }}</h3>
      <p v-if="description" class="muted">{{ description }}</p>
    </div>
    <slot />
  </section>
</template>

<script setup lang="ts">
defineProps<{
  eyebrow?: string
  title?: string
  description?: string
}>()
</script>

<style scoped>
.panel-card {
  min-width: 0;
  padding: clamp(1.2rem, 2vw, 1.6rem);
  border-radius: var(--radius-lg);
  background: var(--surface);
  border: 1px solid var(--line);
  box-shadow: var(--shadow);
  overflow-x: auto;
}

.panel-head {
  margin-bottom: 1.2rem;
}

.panel-head h3 {
  margin: 0.2rem 0 0.35rem;
  font-size: 1.12rem;
  letter-spacing: -.02em;
}

.panel-head p { margin: .25rem 0 0; font-size: .88rem; line-height: 1.5; }

.eyebrow {
  display: inline-flex;
  padding: 0.25rem 0.55rem;
  border-radius: 999px;
  background: var(--accent-soft);
  color: #a96043;
  font-size: 0.8rem;
  font-weight: 700;
}
</style>

