<template>
  <div class="page-shell">
    <PageHero
      eyebrow="订单运营"
      title="订单总览"
      description="查看订单流转；异常订单须说明原因后处理。"
    />

    <PanelCard title="订单列表">
      <table class="data-table">
        <thead>
          <tr>
            <th>订单号</th>
            <th>用户 ID</th>
            <th>跑腿员 ID</th>
            <th>取件点</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in orders" :key="order.id">
            <td>{{ order.order_no }}</td>
            <td>{{ order.user_id }}</td>
            <td>{{ order.runner_id ?? '-' }}</td>
            <td>{{ order.pickup_point }}</td>
            <td><StatusPill :label="order.status" /></td>
            <td class="action-cell">
              <button v-if="['待接单', '待取件'].includes(order.status)" class="button-secondary" type="button" @click="selectedOrder = order">处理异常</button>
              <span v-else class="muted">按正常流程处理</span>
            </td>
          </tr>
        </tbody>
      </table>
    </PanelCard>
    <PanelCard v-if="selectedOrder" title="异常处理" :description="`${selectedOrder.order_no} · ${selectedOrder.status}`">
      <form class="exception-form" @submit.prevent="resolveException">
        <div class="field"><label for="exception-action">处理方式</label><select id="exception-action" v-model="action">
          <option v-if="selectedOrder.status === '待取件'" value="reopen">重新开放接单</option>
          <option value="cancel">取消订单</option>
        </select></div>
        <div class="field"><label for="exception-reason">处理原因</label><textarea id="exception-reason" v-model.trim="reason" minlength="5" maxlength="300" required placeholder="说明联系结果和处理依据" /></div>
        <div class="action-cell"><button class="button-primary" type="submit" :disabled="reason.length < 5">确认处理</button><button class="button-secondary" type="button" @click="selectedOrder = null">取消</button></div>
      </form>
    </PanelCard>
    <PanelCard title="近期操作记录" description="保留管理员处理订单、账号、投诉和规则的操作。">
      <div v-if="!auditLogs.length" class="muted">暂无操作记录。</div>
      <div v-for="log in auditLogs" :key="log.id" class="audit-row"><strong>{{ log.action }}</strong><span>{{ log.target_type }} #{{ log.target_id ?? '-' }}</span><span>{{ log.detail }}</span><small>{{ log.created_at }}</small></div>
    </PanelCard>
    <p v-if="message" role="status">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'

import { fetchAdminOrders, fetchAuditLogs, updateAdminOrder } from '../../api/modules/admin'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import StatusPill from '../../components/common/StatusPill.vue'
import type { AuditLog, Order } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const orders = ref<Order[]>([])
const auditLogs = ref<AuditLog[]>([])
const selectedOrder = ref<Order | null>(null)
const action = ref<'reopen' | 'cancel'>('reopen')
const reason = ref('')
const message = ref('')

const loadOrders = async () => {
  orders.value = await fetchAdminOrders()
  auditLogs.value = await fetchAuditLogs()
}

const resolveException = async () => {
  if (!selectedOrder.value) return
  try {
    const orderId = selectedOrder.value.id
    await updateAdminOrder(orderId, { action: action.value, reason: reason.value })
    await loadOrders()
    await session.refresh()
    selectedOrder.value = null
    reason.value = ''
    message.value = `订单 #${orderId} 的异常已处理。`
  } catch (error) {
    console.error(error)
    message.value = '更新订单失败。'
  }
}

watch(selectedOrder, (order) => { action.value = order?.status === '待取件' ? 'reopen' : 'cancel'; reason.value = '' })

onMounted(async () => {
  try {
    await loadOrders()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.action-cell {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}
.exception-form { display: grid; gap: .9rem; max-width: 720px; }
.audit-row { display: grid; grid-template-columns: 110px 120px minmax(0, 1fr) 150px; gap: .8rem; align-items: start; padding: .8rem 0; border-bottom: 1px solid var(--line); font-size: .82rem; }
.audit-row:last-child { border-bottom: 0; }
.audit-row small { color: var(--text-soft); }
@media (max-width: 700px) { .audit-row { grid-template-columns: 1fr 1fr; } }
</style>
