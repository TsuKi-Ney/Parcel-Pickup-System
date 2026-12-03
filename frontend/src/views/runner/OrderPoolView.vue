<template>
  <div class="page-shell">
    <PageHero
      eyebrow="跑腿接单"
      title="待接订单"
      description="查看可接订单与楼栋分布，选择合适的配送路线。"
    />

    <div class="grid-two">
      <PanelCard title="待接订单池">
        <table class="data-table">
          <thead>
            <tr>
              <th>订单号</th>
              <th>取件点</th>
              <th>目标楼栋</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="order in availableOrders" :key="order.id" :class="{ 'is-current': order.id === session.activeOrderId }">
              <td>{{ order.order_no }}</td>
              <td>{{ order.pickup_point }}</td>
              <td>{{ order.dorm_building }}</td>
              <td><StatusPill :label="order.status" /></td>
              <td>
                <button class="button-secondary" type="button" @click="grab(order.id)">立即抢单</button>
              </td>
            </tr>
          </tbody>
        </table>
        <p v-if="!availableOrders.length" class="muted">目前没有待接订单。</p>
      </PanelCard>

      <PanelCard title="楼栋路线看板">
        <div v-for="item in routeBoard" :key="item.dorm_building" class="board-item">
          <strong>{{ item.dorm_building }}</strong>
          <p>待接订单数：{{ item.order_count }}</p>
          <span class="muted">最晚期望送达：{{ item.latest_expected_delivery_at || '暂无要求' }}</span>
        </div>
      </PanelCard>
    </div>
    <PanelCard title="我的配送" description="已接订单可从这里继续取件和配送。">
      <div v-if="!myOrders.length" class="muted">还没有已接订单。</div>
      <div v-for="order in myOrders" :key="order.id" class="assigned-order">
        <div><strong>{{ order.order_no }}</strong><p class="muted">{{ order.pickup_point }} → {{ order.dorm_building }} {{ order.dorm_room }} · {{ order.status }}</p><p class="muted">收件人 {{ order.recipient_name }} · {{ order.recipient_phone || '未留电话' }}</p></div>
        <button class="button-secondary" type="button" @click="continueOrder(order)">继续处理</button>
      </div>
    </PanelCard>
    <p v-if="message" class="pool-message" role="status">{{ message }} <RouterLink v-if="session.activeOrder?.status === '待取件'" to="/security/pickup-code">前往取件核验 →</RouterLink></p>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { claimOrder, fetchRunnerOverview } from '../../api/modules/runner'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import StatusPill from '../../components/common/StatusPill.vue'
import type { Order, RunnerOverview } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const router = useRouter()
const message = ref('')
const overview = ref<RunnerOverview>({
  pending_orders: [],
  route_board: [],
})
const availableOrders = computed(() => overview.value.pending_orders)
const myOrders = computed(() => session.orders.filter(order => order.runner_id === session.runnerId && !['已送达', '已取消'].includes(order.status)))
const continueOrder = async (order: Order) => {
  session.selectOrder(order.id)
  await router.push(order.status === '待取件' ? '/security/pickup-code' : order.status === '已取件' ? '/runner/delivery' : '/delivery/sign')
}
const routeBoard = computed(() => {
  const counts = new Map<string, { dorm_building: string; order_count: number; latest_expected_delivery_at: string | null }>()
  for (const order of availableOrders.value) {
    const item = counts.get(order.dorm_building) ?? { dorm_building: order.dorm_building, order_count: 0, latest_expected_delivery_at: null }
    item.order_count += 1
    if (order.expected_delivery_at && (!item.latest_expected_delivery_at || order.expected_delivery_at > item.latest_expected_delivery_at)) {
      item.latest_expected_delivery_at = order.expected_delivery_at
    }
    counts.set(order.dorm_building, item)
  }
  return [...counts.values()]
})

const loadOverview = async () => {
  overview.value = await fetchRunnerOverview()
}
watch(() => session.activeOrderId, () => { void loadOverview() })

const grab = async (orderId: number) => {
  try {
    await claimOrder(orderId, session.runnerId)
    session.selectOrder(orderId)
    await Promise.all([loadOverview(), session.refresh()])
    message.value = '接单成功。'
  } catch (error) {
    console.error(error)
    message.value = '接单失败，请刷新订单池后重试。'
  }
}

onMounted(async () => {
  try {
    await loadOverview()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.board-item + .board-item {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--line);
}

.board-item p {
  margin: 0.35rem 0;
}
.is-current { background: #fff8f3; }
.pool-message { color: var(--primary); font-weight: 700; }
.assigned-order { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: .8rem 0; border-bottom: 1px solid var(--line); }
.assigned-order:last-child { border-bottom: 0; }
.assigned-order p { margin: .3rem 0 0; }
</style>
