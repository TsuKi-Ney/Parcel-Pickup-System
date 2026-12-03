<template>
  <span class="status-pill" :data-tone="tone">{{ label }}</span>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  label: string
}>()

const tone = computed(() => {
  if (['已送达', '已签收', '已取件'].includes(props.label)) return 'success'
  if (['配送中', '待取件', '待确认收货'].includes(props.label)) return 'warning'
  if (['已取消', '待处理'].includes(props.label)) return 'danger'
  return 'neutral'
})
</script>

<style scoped>
.status-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.28rem 0.65rem;
  border-radius: 999px;
  font-size: 0.82rem;
  font-weight: 700;
}

.status-pill[data-tone='success'] {
  color: var(--success);
  background: rgba(45, 130, 84, 0.12);
}

.status-pill[data-tone='warning'] {
  color: #8b5b1f;
  background: rgba(234, 142, 45, 0.16);
}

.status-pill[data-tone='danger'] {
  color: var(--danger);
  background: rgba(193, 79, 62, 0.12);
}

.status-pill[data-tone='neutral'] {
  color: var(--text-soft);
  background: rgba(86, 117, 106, 0.12);
}
</style>

