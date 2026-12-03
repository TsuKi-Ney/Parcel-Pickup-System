<template>
  <div class="page-shell delivery-sign-page">
    <PageHero
      eyebrow="交接记录"
      title="提交送达凭证"
      description="记录交接方式和地点，等待同学确认收货。"
    />

    <PanelCard v-if="!session.activeOrder" title="尚未选择订单" description="从我的配送选择配送中的订单后，可提交送达凭证。">
      <RouterLink class="button-secondary" to="/runner/pool">前往我的配送</RouterLink>
    </PanelCard>
    <div v-else class="grid-two delivery-grid">
      <div class="delivery-column">
        <PanelCard title="提交送达凭证" description="记录送达时间和地点，等待下单同学确认收货。">
          <form class="delivery-form" @submit.prevent="submitProof">
            <div class="field-grid">
              <div class="field">
                <label>送达方式</label>
                <select v-model="proofForm.proof_type">
                  <option value="当面交接">当面交接</option>
                  <option value="拍照留证">拍照留证</option>
                  <option v-if="delegates.length" value="授权代收">授权代收</option>
                </select>
              </div>
              <div class="field">
                <label>签收人</label>
                <input v-model="proofForm.recipient_name" />
              </div>
              <div class="field">
                <label>凭证图片地址</label>
                <input v-model="proofForm.photo_url" :required="proofForm.proof_type === '拍照留证'" :placeholder="proofForm.proof_type === '拍照留证' ? '拍照留证时必填图片地址' : '可留空'" />
              </div>
            </div>
            <div class="field form-grow">
              <label>地点说明</label>
              <textarea v-model="proofForm.location_note" placeholder="如：宿舍门口鞋柜旁，已电话确认" />
            </div>
            <button class="button-primary" type="submit" :disabled="session.activeOrder.status !== '配送中'">提交送达凭证</button>
          </form>

          <p v-if="message" class="result-text">{{ message }}</p>
          <RouterLink v-if="session.activeOrder.status === '已送达'" to="/runner/pool">返回订单池 →</RouterLink>
        </PanelCard>

        <PanelCard title="送达凭证" description="按订单查看当前已生成的交接记录。">
          <form class="delivery-form inline-form" @submit.prevent="loadProof">
            <span class="muted">订单 {{ session.activeOrder.order_no }}</span>
            <button class="button-secondary" type="submit">查询凭证</button>
          </form>

          <div v-if="proofRecord" class="proof-card">
            <strong>{{ proofRecord.proof_type }}</strong>
            <p>签收人：{{ proofRecord.recipient_name || '未填写' }}</p>
            <p>凭证提交：{{ proofRecord.created_at }}</p>
            <p>同学确认：{{ proofRecord.signed_at || '待确认' }}</p>
            <p>地点说明：{{ proofRecord.location_note || '无' }}</p>
            <span class="muted">签收状态：{{ proofRecord.sign_status }}</span>
          </div>
          <p v-else class="muted">当前订单暂无签收凭证。</p>
        </PanelCard>
      </div>

      <div class="delivery-column">
        <PanelCard title="同学授权的代收人" description="代收信息由下单同学填写；选择授权代收时，接收人姓名需与授权记录一致。">
          <div class="delegate-list">
            <div v-for="item in delegates" :key="item.id" class="delegate-item">
              <strong>{{ item.name }}</strong>
              <p>{{ item.relation }} / {{ item.phone }}</p>
              <span class="muted">授权状态：{{ item.is_verified ? '已授权' : '未授权' }}</span>
            </div>
          </div>
        </PanelCard>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { confirmDelivery, fetchDelegates, fetchDeliveryProof } from '../../api/modules/delivery'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { DelegateReceiver, DeliveryProof } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const proofForm = reactive({
  runner_id: session.runnerId,
  order_id: session.activeOrderId,
  proof_type: '当面交接',
  recipient_name: session.activeOrder?.recipient_name ?? '',
  photo_url: '',
  location_note: '',
})

const proofQueryOrderId = ref(session.activeOrderId)
const message = ref('')
const delegates = ref<DelegateReceiver[]>([])
const proofRecord = ref<DeliveryProof | null>(null)
watch(() => session.activeOrderId, (id) => {
  proofForm.order_id = id
  proofForm.recipient_name = session.activeOrder?.recipient_name ?? ''
  proofQueryOrderId.value = id
  if (id) void Promise.all([loadDelegates(), loadProof()])
})

const loadDelegates = async () => {
  delegates.value = await fetchDelegates(session.activeOrderId)
}

const loadProof = async () => {
  proofRecord.value = await fetchDeliveryProof(proofQueryOrderId.value)
}

const submitProof = async () => {
  try {
    const proof = await confirmDelivery(proofForm.order_id, {
      runner_id: proofForm.runner_id,
      proof_type: proofForm.proof_type,
      photo_url: proofForm.photo_url || null,
      recipient_name: proofForm.recipient_name || null,
      location_note: proofForm.location_note || null,
    })
    message.value = `送达凭证已提交，当前状态：${proof.sign_status}。请等待同学确认收货。`
    proofQueryOrderId.value = proofForm.order_id
    await session.refresh()
    await loadProof()
  } catch (error) {
    console.error(error)
    message.value = '提交失败，请检查订单状态和代收人授权。'
  }
}

onMounted(async () => {
  try {
    if (session.activeOrderId) await Promise.all([loadDelegates(), loadProof()])
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.delivery-sign-page {
  align-content: start;
  gap: 1rem;
}

.delivery-sign-page :deep(.panel-card) {
  display: flex;
  flex-direction: column;
  height: auto;
  padding: 1.15rem 1.25rem;
}

.delivery-grid {
  align-items: start;
  gap: 1.25rem;
}

.delivery-column {
  min-width: 0;
  display: grid;
  align-content: start;
  gap: 1rem;
}

.delivery-form {
  display: grid;
  gap: 0.8rem;
}

.inline-form {
  grid-template-columns: minmax(0, 1fr) auto;
  align-items: end;
}

.form-grow {
  flex: 1;
}

.inline-check {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.delegate-list {
  margin-top: 0.85rem;
  display: grid;
  gap: 0.7rem;
  overflow: visible;
}

.delegate-item,
.proof-card {
  padding-bottom: 0.7rem;
  border-bottom: 1px solid var(--line);
}

.delegate-item:last-child,
.proof-card:last-child {
  border-bottom: 0;
  padding-bottom: 0;
}

.delegate-item p,
.proof-card p {
  margin: 0.3rem 0;
}

.result-text {
  margin-top: 0.75rem;
  color: var(--primary);
  font-weight: 700;
}

@media (max-width: 960px) {
  .delivery-sign-page {
    height: auto;
    overflow: visible;
    grid-template-rows: none;
  }

  .delegate-list {
    overflow: visible;
  }

  .inline-form {
    grid-template-columns: 1fr;
  }
}
</style>
