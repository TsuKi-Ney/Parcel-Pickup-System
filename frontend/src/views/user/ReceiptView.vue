<template>
  <div class="page-shell">
    <PageHero eyebrow="送达交接" title="确认收货" description="查看跑腿员提交的送达凭证，核对包裹后确认完成。" />
    <PanelCard v-if="!session.activeOrder" title="请选择订单" description="从我的订单中选择待确认收货的订单。">
      <RouterLink class="button-secondary" to="/user/orders">前往我的订单</RouterLink>
    </PanelCard>
    <PanelCard v-if="session.activeOrder && !['已送达', '已取消'].includes(session.activeOrder.status)" title="授权代收人" description="只有你授权的人，跑腿员才能作为代收人选择。">
      <form class="delegate-form" @submit.prevent="saveDelegate">
        <div class="field"><label for="delegate-name">代收人姓名</label><input id="delegate-name" v-model.trim="delegate.name" required /></div>
        <div class="field"><label for="delegate-relation">与你的关系</label><input id="delegate-relation" v-model.trim="delegate.relation" required placeholder="如：室友" /></div>
        <div class="field"><label for="delegate-phone">联系电话</label><input id="delegate-phone" v-model.trim="delegate.phone" required /></div>
        <button class="button-secondary" type="submit">保存授权</button>
      </form>
      <p v-if="delegateMessage" role="status">{{ delegateMessage }}</p>
      <div v-for="item in delegates" :key="item.id" class="delegate-item">{{ item.name }} · {{ item.relation }} · {{ item.phone }}</div>
    </PanelCard>
    <PanelCard v-if="session.activeOrder" title="送达凭证" :description="`${session.activeOrder.order_no} · ${session.activeOrder.status}`">
      <div v-if="proof" class="receipt-details">
        <p><span>交接方式</span><strong>{{ proof.proof_type }}</strong></p>
        <p><span>接收人</span><strong>{{ proof.recipient_name || '未填写' }}</strong></p>
        <p><span>地点说明</span><strong>{{ proof.location_note || '未填写' }}</strong></p>
        <p><span>提交时间</span><strong>{{ proof.created_at }}</strong></p>
        <p v-if="proof.photo_url"><span>照片凭证</span><a :href="proof.photo_url" target="_blank" rel="noopener noreferrer">查看照片</a></p>
      </div>
      <p v-else class="muted">跑腿员尚未提交送达凭证。</p>
      <div class="receipt-actions">
        <button class="button-primary" type="button" :disabled="busy || !proof || session.activeOrder.status !== '待确认收货'" @click="confirm">{{ busy ? '提交中…' : '确认已收到包裹' }}</button>
        <RouterLink class="button-secondary" to="/feedback/complaints">包裹有问题？发起投诉</RouterLink>
      </div>
      <p v-if="message" role="status">{{ message }}</p>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { authorizeDelegate, confirmReceipt, fetchMyDelegates, fetchMyDeliveryProof } from '../../api/modules/order'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'
import type { DelegateReceiver, DeliveryProof } from '../../types'

const session = useSessionStore()
const proof = ref<DeliveryProof | null>(null)
const busy = ref(false)
const message = ref('')
const delegates = ref<DelegateReceiver[]>([])
const delegate = reactive({ name: '', relation: '', phone: '' })
const delegateMessage = ref('')
const load = async (id: number) => {
  proof.value = id ? await fetchMyDeliveryProof(id) : null
  delegates.value = id ? await fetchMyDelegates(id) : []
  message.value = ''
}
const saveDelegate = async () => {
  if (!session.activeOrderId) return
  try {
    await authorizeDelegate(session.activeOrderId, delegate)
    delegates.value = await fetchMyDelegates(session.activeOrderId)
    delegate.name = ''; delegate.relation = ''; delegate.phone = ''
    delegateMessage.value = '代收人已授权。'
  } catch (error) {
    console.error(error)
    delegateMessage.value = '保存失败，请检查订单状态和填写内容。'
  }
}
watch(() => session.activeOrderId, (id) => { void load(id) }, { immediate: true })
const confirm = async () => {
  if (!session.activeOrderId || busy.value) return
  busy.value = true
  try {
    await confirmReceipt(session.activeOrderId)
    await session.refresh()
    await load(session.activeOrderId)
    message.value = '收货已确认。现在可以评价这笔订单。'
  } catch (error) {
    console.error(error)
    message.value = '确认失败，请刷新订单状态后重试。'
  } finally { busy.value = false }
}
</script>

<style scoped>
.receipt-details { display: grid; gap: .55rem; max-width: 720px; margin: 1rem 0; }
.receipt-details p { display: grid; grid-template-columns: 90px 1fr; gap: 1rem; margin: 0; padding: .8rem 0; border-bottom: 1px solid var(--line); }
.receipt-details span { color: var(--text-soft); }
.receipt-actions { display: flex; flex-wrap: wrap; gap: .7rem; margin-top: 1.5rem; }
.delegate-form { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .8rem; }
.delegate-form button { grid-column: 1 / -1; justify-self: start; }
.delegate-item { padding: .7rem 0; border-top: 1px solid var(--line); }
@media (max-width: 700px) { .delegate-form { grid-template-columns: 1fr; } }
</style>
