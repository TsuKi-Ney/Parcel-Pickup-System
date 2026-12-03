<template>
  <div class="page-shell">
    <PageHero
      eyebrow="我的代取"
      title="我的订单"
      description="查看每笔订单的进度。未接单的订单可以修改或取消。"
    />

    <PanelCard title="订单列表" description="选择订单可继续查看取件、配送与签收进度。">
      <div v-if="!orders.length" class="empty-state">还没有订单。可以先到「创建订单」发布一笔代取。</div>
      <table v-else class="data-table order-table">
        <thead>
          <tr>
            <th>订单号</th>
            <th>取件点</th>
            <th>寝室地址</th>
            <th>脱敏取件码</th>
            <th>状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in orders" :key="order.id" :class="{ 'current-order': order.id === session.activeOrderId }">
            <td data-label="订单号">{{ order.order_no }}</td>
            <td data-label="取件点">{{ order.pickup_point }}</td>
            <td data-label="寝室地址">{{ order.dorm_building }} {{ order.dorm_room }}</td>
            <td data-label="取件码">{{ order.pickup_code_masked }}</td>
            <td data-label="状态"><StatusPill :label="order.status" /></td>
            <td data-label="操作">
              <div class="action-cell">
                <button v-if="order.status === '待接单'" class="table-action" type="button" @click="applyEdit(order.id)">编辑</button>
                <button v-if="order.status === '待接单'" class="table-action danger" type="button" @click="cancel(order.id)">取消</button>
                <button v-if="['待取件', '待确认收货', '已送达'].includes(order.status)" class="table-action" type="button" @click="openOrder(order)">{{ order.status === '待取件' ? '确认取件' : order.status === '待确认收货' ? '确认收货' : '评价订单' }}</button>
                <button class="table-action" type="button" @click="session.selectOrder(order.id)">查看详情</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>

    </PanelCard>

    <PanelCard v-if="session.activeOrder" title="订单详情" :description="session.activeOrder.order_no">
      <div class="detail-grid">
        <p><span>当前进度</span><StatusPill :label="session.activeOrder.status" /></p>
        <p><span>代取路线</span><strong>{{ session.activeOrder.pickup_point }} → {{ session.activeOrder.dorm_building }} {{ session.activeOrder.dorm_room }}</strong></p>
        <p><span>预估服务费</span><strong>¥ {{ session.activeOrder.estimated_fee }}</strong></p>
        <p><span>接单时间</span><strong>{{ session.activeOrder.claimed_at || '尚未接单' }}</strong></p>
        <p><span>取件时间</span><strong>{{ session.activeOrder.picked_at || '尚未取件' }}</strong></p>
        <p><span>收货时间</span><strong>{{ session.activeOrder.delivered_at || '尚未确认收货' }}</strong></p>
      </div>
      <div class="edit-actions"><RouterLink v-if="['待确认收货', '已送达'].includes(session.activeOrder.status)" class="button-secondary" to="/user/receipt">查看送达凭证</RouterLink><RouterLink class="button-secondary" to="/feedback/complaints">反馈问题</RouterLink></div>
    </PanelCard>

    <PanelCard v-if="editForm.order_id" title="编辑订单" :description="`订单 #${editForm.order_id} · 仅未接单时可修改`">
      <form class="page-shell edit-form" @submit.prevent="submitEdit">
        <div class="field-grid">
          <div class="field">
            <label for="edit-point">取件点</label>
            <input id="edit-point" v-model="editForm.pickup_point" required />
          </div>
          <div class="field">
            <label for="edit-building">宿舍楼栋</label>
            <input id="edit-building" v-model="editForm.dorm_building" required />
          </div>
          <div class="field">
            <label for="edit-room">寝室号</label>
            <input id="edit-room" v-model="editForm.dorm_room" required />
          </div>
          <div class="field">
            <label for="edit-code">新取件码</label>
            <input id="edit-code" v-model="editForm.pickup_code" type="password" placeholder="不修改可留空" />
          </div>
          <div class="field">
            <label for="edit-time">期望送达时间</label>
            <DateTimePicker id="edit-time" v-model="editForm.expected_delivery_at" />
          </div>
        </div>
        <div class="field">
          <label for="edit-note">备注</label>
          <input id="edit-note" v-model="editForm.note" />
        </div>
        <div class="edit-actions">
          <button class="button-primary" type="submit">保存修改</button>
          <button class="button-secondary" type="button" @click="editForm.order_id = 0">收起编辑</button>
        </div>
      </form>
    </PanelCard>
    <p v-if="message" class="operation-message" :class="{ error: messageIsError }" role="status">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { cancelOrder, fetchOrders, updateOrder } from '../../api/modules/order'
import DateTimePicker from '../../components/common/DateTimePicker.vue'
import StatusPill from '../../components/common/StatusPill.vue'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { Order } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const router = useRouter()
const orders = ref<Order[]>([])
const message = ref('')
const messageIsError = ref(false)
const editForm = reactive({
  order_id: 0,
  pickup_point: '',
  dorm_building: '',
  dorm_room: '',
  pickup_code: '',
  note: '',
  expected_delivery_at: '',
})

const loadOrders = async () => {
  orders.value = await fetchOrders(session.studentId)
  await session.refresh()
}
const openOrder = async (order: Order) => {
  session.selectOrder(order.id)
  const next = order.status === '待取件' ? '/security/pickup-code' : order.status === '待确认收货' ? '/user/receipt' : '/feedback/reviews'
  await router.push(next)
}
watch(() => session.activeOrderId, () => { void loadOrders() })

const applyEdit = (orderId: number) => {
  const order = orders.value.find((item) => item.id === orderId)
  if (!order) return
  editForm.order_id = order.id
  editForm.pickup_point = order.pickup_point
  editForm.dorm_building = order.dorm_building
  editForm.dorm_room = order.dorm_room
  editForm.pickup_code = ''
  editForm.note = order.note ?? ''
  editForm.expected_delivery_at = order.expected_delivery_at ? order.expected_delivery_at.slice(0, 16) : ''
}

const submitEdit = async () => {
  if (!editForm.order_id) return
  try {
    await updateOrder(editForm.order_id, {
      pickup_point: editForm.pickup_point,
      dorm_building: editForm.dorm_building,
      dorm_room: editForm.dorm_room,
      pickup_code: editForm.pickup_code || undefined,
      note: editForm.note || null,
      expected_delivery_at: editForm.expected_delivery_at ? new Date(editForm.expected_delivery_at).toISOString() : null,
    })
    editForm.order_id = 0
    await loadOrders()
    messageIsError.value = false
    message.value = '订单信息已更新'
  } catch (error) {
    console.error(error)
    messageIsError.value = true
    message.value = '保存失败，请确认订单仍处于待接单状态'
  }
}

const cancel = async (orderId: number) => {
  try {
    await cancelOrder(orderId)
    if (editForm.order_id === orderId) editForm.order_id = 0
    await loadOrders()
    messageIsError.value = false
    message.value = '订单已取消'
  } catch (error) {
    console.error(error)
    messageIsError.value = true
    message.value = '取消失败，请确认订单仍处于待接单状态'
  }
}

onMounted(async () => {
  try {
    await loadOrders()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.empty-state { padding: 2.5rem 1rem; color: var(--text-soft); text-align: center; font-size: .9rem; }
.action-cell { display: flex; align-items: center; gap: .35rem; white-space: nowrap; }
.table-action { padding: .42rem .64rem; border-radius: 8px; background: #f4f5f4; color: var(--primary); font-size: .78rem; font-weight: 700; }
.table-action:hover { background: var(--primary-soft); }
.table-action.danger { color: #ad5e4d; background: #fff4f0; }
.table-action.danger:hover { background: #ffe9e1; }
.current-order { background: #fffaf7; }
.no-action { font-size: .8rem; white-space: nowrap; }
.edit-form { gap: .95rem; }
.edit-actions { display: flex; flex-wrap: wrap; gap: .65rem; }
.operation-message { margin: 0; padding: .78rem 1rem; border-radius: 10px; background: #eef6f0; color: #387154; font-size: .84rem; }
.operation-message.error { background: #fff0ec; color: #a34e40; }
.detail-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .4rem 1.5rem; margin-bottom: 1rem; }
.detail-grid p { display: flex; justify-content: space-between; gap: 1rem; padding: .7rem 0; border-bottom: 1px solid var(--line); margin: 0; }
.detail-grid span { color: var(--text-soft); }
@media (max-width: 700px) { .detail-grid { grid-template-columns: 1fr; } }
@media (max-width: 700px) {
  .order-table { display: block; min-width: 0; }
  .order-table thead { display: none; }
  .order-table tbody { display: grid; gap: .8rem; }
  .order-table tr { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .65rem .8rem; padding: .95rem 0; border-bottom: 1px solid var(--line); }
  .order-table tr:last-child { border-bottom: 0; }
  .order-table td { display: flex; flex-direction: column; align-items: flex-start; gap: .2rem; min-width: 0; padding: 0; border: 0; font-size: .86rem; overflow-wrap: anywhere; }
  .order-table td::before { content: attr(data-label); color: #9aa2a3; font-size: .71rem; font-weight: 500; }
  .order-table td:first-child { grid-column: 1 / -1; font-weight: 750; }
  .order-table td:last-child { grid-column: 1 / -1; }
  .order-table td.inactive-action { display: none; }
}
</style>
