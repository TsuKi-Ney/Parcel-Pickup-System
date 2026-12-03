<template>
  <header class="hero" :class="{ 'hero-single': !hasMeta }">
    <div class="hero-copy">
      <h1>{{ title }}</h1>
      <p>{{ description }}</p>
    </div>
    <div v-if="hasMeta" class="hero-meta">
      <slot />
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed, useSlots } from 'vue'

defineProps<{
  eyebrow?: string
  title: string
  description: string
}>()

const slots = useSlots()
const hasMeta = computed(() => Boolean(slots.default?.().length))
</script>

<style scoped>
.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  min-width: 0;
  padding: 1rem 1.25rem;
  border: 1px solid var(--line);
  border-left: 3px solid var(--accent);
  border-radius: 15px;
  background: #fff;
  box-shadow: 0 7px 20px rgba(35, 42, 46, .025);
}
.hero-copy { min-width: 0; }
.hero h1 { margin: 0 0 .25rem; color: var(--text); font-size: clamp(1.2rem, 1.45vw, 1.45rem); font-weight: 760; line-height: 1.3; letter-spacing: -.015em; overflow-wrap: anywhere; }
.hero p { margin: 0; max-width: 70ch; color: var(--text-soft); font-size: .8rem; line-height: 1.5; overflow-wrap: anywhere; text-wrap: pretty; }
.hero-meta { display: flex; align-items: center; gap: .75rem; flex: none; }
@media (max-width: 700px) { .hero { padding: .85rem 1rem; align-items: flex-start; }.hero-meta { display: none; } }
</style>
