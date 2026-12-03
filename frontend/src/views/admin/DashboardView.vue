<template>
  <div class="page-shell">
    <PageHero
      eyebrow="运营概览"
      title="校园服务，一目了然"
      description="查看订单流转与服务表现，及时发现需要跟进的校园配送问题。"
    />

    <div class="metrics">
      <div class="metric"><span>订单总量</span><strong>{{ stats.total_orders }}</strong><small>累计创建订单</small></div>
      <div class="metric"><span>等待接单</span><strong>{{ stats.pending_orders }}</strong><small>等待跑腿员响应</small></div>
      <div class="metric"><span>配送中</span><strong>{{ stats.delivering_orders }}</strong><small>正在前往交接</small></div>
      <div class="metric"><span>投诉率</span><strong>{{ stats.complaint_rate }}<em>%</em></strong><small>需关注服务体验</small></div>
      <div class="metric"><span>超时订单</span><strong>{{ stats.overdue_orders }}</strong><small>依据当前超时规则</small></div>
      <div class="metric"><span>超时投诉</span><strong>{{ stats.overdue_complaints }}</strong><small>超过受理时限</small></div>
    </div>

    <div class="grid-two">
      <PanelCard title="热门配送路线" description="按取件点与宿舍楼聚合的订单数量">
        <div v-if="!hotspots.length" class="empty-state">暂无路线数据</div>
        <div v-for="(item, index) in hotspots" :key="`${item.pickup_point}-${item.dorm_building}`" class="board-item">
          <span class="rank">{{ String(index + 1).padStart(2, '0') }}</span>
          <div><strong>{{ item.pickup_point }}</strong><p>送往 {{ item.dorm_building }}</p></div>
          <b>{{ item.order_count }} 单</b>
        </div>
      </PanelCard>
      <PanelCard title="服务观察" description="结合订单进度与服务反馈关注履约质量">
        <div class="insight"><span class="insight-icon">◎</span><div><strong>平均信用分</strong><p>当前平台用户的平均信用分</p></div><b>{{ stats.average_credit_score }}</b></div>
        <div class="insight"><span class="insight-icon amber">↗</span><div><strong>订单处理建议</strong><p>优先关注待接单与超时订单</p></div></div>
        <div class="notice">建议优先处理待接单与投诉工单，保障配送时效和交接质量。</div>
      </PanelCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { fetchDashboardStats, fetchHotspots } from '../../api/modules/admin'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { DashboardStats, HotspotStat } from '../../types'

const stats = ref<DashboardStats>({
  total_orders: 0,
  pending_orders: 0,
  delivering_orders: 0,
  complaint_rate: 0,
  average_credit_score: 0,
  overdue_orders: 0,
  overdue_complaints: 0,
})
const hotspots = ref<HotspotStat[]>([])

onMounted(async () => {
  try {
    stats.value = await fetchDashboardStats()
    hotspots.value = await fetchHotspots()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.metrics { display: grid; grid-template-columns: minmax(0,1fr); gap: .7rem; }
.metric { display: grid; grid-template-columns: minmax(0,1fr) auto; align-items: center; gap: .15rem 1rem; min-height: 84px; padding: 1rem 1.3rem; background: #fff; border: 1px solid var(--line); border-radius: 16px; box-shadow: var(--shadow); }
.metric span { color: var(--text-soft); font-size: .84rem; }
.metric strong { grid-column: 2; grid-row: 1 / 3; margin: 0; color: var(--text); font-size: 1.8rem; line-height: 1; letter-spacing: -.04em; }
.metric em { margin-left: .1rem; font-size: 1rem; font-style: normal; }
.metric small { grid-column: 1; color: #99a3a4; font-size: .73rem; }
.board-item { display: flex; align-items: center; gap: .9rem; padding: .85rem .1rem; border-bottom: 1px solid var(--line); }
.board-item:last-child { border-bottom: 0; }
.board-item div { flex: 1; min-width: 0; }
.board-item strong { color: #3f4a4e; font-size: .88rem; }
.board-item p { margin: .2rem 0 0; color: #94a39a; font-size: .76rem; }
.board-item b { color: #ad6549; font-size: .8rem; white-space: nowrap; }
.rank { display: grid; place-items: center; width: 30px; height: 30px; flex: none; border-radius: 9px; color: #ab6549; background: var(--accent-soft); font-size: .73rem; font-weight: 800; }
.insight { display: flex; align-items: center; gap: .85rem; padding: .9rem 0; border-bottom: 1px solid var(--line); }
.insight div { flex: 1; }.insight strong { font-size: .89rem; }.insight p { margin: .2rem 0 0; color: #939fa1; font-size: .76rem; }.insight b { color: var(--text); font-size: 1.25rem; }
.insight-icon { display: grid; place-items: center; width: 36px; height: 36px; border-radius: 11px; color: var(--primary); background: var(--primary-soft); font-size: 1.2rem; }.insight-icon.amber { color: #b67154; background: var(--accent-soft); }
.notice { margin-top: 1.1rem; padding: .85rem 1rem; border-radius: 12px; background: #f8f8f6; color: #757e80; font-size: .78rem; line-height: 1.6; }
.empty-state { padding: 2rem; text-align: center; color: #9caea1; }
@media (max-width: 600px) { .metric { padding: .85rem 1rem; }.metric strong { font-size: 1.5rem; } }
</style>
