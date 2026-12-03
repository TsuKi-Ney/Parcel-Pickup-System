<template>
  <div class="page-shell">
    <PageHero eyebrow="服务记录" :title="session.role === 'runner' ? '我的信用' : '我的评价'" description="仅展示与你有关的服务记录。" />
    <PanelCard title="个人概览">
      <div class="metrics"><div><small>已完成订单</small><strong>{{ profile?.completed_orders ?? 0 }}</strong></div><div><small>{{ session.role === 'runner' ? '收到评价' : '已写评价' }}</small><strong>{{ profile?.rating_count ?? 0 }}</strong></div><div v-if="session.role === 'runner'"><small>平均评分</small><strong>{{ profile?.rating_average ?? '暂无' }}</strong></div><div v-if="session.role === 'runner'"><small>信用分</small><strong>{{ profile?.credit_score ?? '—' }}</strong></div></div>
    </PanelCard>
    <PanelCard :title="session.role === 'runner' ? '收到的评价' : '我写的评价'">
      <p v-if="!profile?.reviews.length" class="muted">暂无评价记录。</p>
      <div v-for="review in profile?.reviews" :key="review.id" class="review-row"><strong>订单 #{{ review.order_id }}</strong><p>速度 {{ review.score_speed }} · 态度 {{ review.score_attitude }} · 完整性 {{ review.score_integrity }}</p><span>{{ review.content || '未填写文字评价' }}</span></div>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { fetchMyCredit } from '../../api/modules/feedback'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'
import type { CreditProfile } from '../../types'

const session = useSessionStore()
const profile = ref<CreditProfile | null>(null)
onMounted(async () => { try { profile.value = await fetchMyCredit() } catch (error) { console.error(error) } })
</script>

<style scoped>.metrics { display: flex; flex-wrap: wrap; gap: 2rem; }.metrics div { display: grid; gap: .35rem; min-width: 100px; }.metrics small,.review-row span { color: var(--text-soft); }.metrics strong { font-size: 1.5rem; }.review-row { padding: .8rem 0; border-bottom: 1px solid var(--line); }.review-row:last-child { border-bottom: 0; }.review-row p { margin: .35rem 0; }</style>
