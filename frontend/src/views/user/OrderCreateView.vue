<template>
  <div class="page-shell create-order-page">
    <PageHero
      eyebrow="校园快递 · 代取服务"
      title="发起一次安心代取"
      description="填好取件信息与楼栋位置，跑腿员接单后就能按流程帮你送达。"
    />

    <div class="order-layout">
    <PanelCard title="填写代取信息" description="带 * 的信息为必填项，取件码仅在接单后向对应跑腿员展示。">
      <form class="order-form" @submit.prevent="submitOrder">
        <div v-if="addresses.length" class="field"><label for="saved-address">使用常用地址</label><select id="saved-address" v-model.number="selectedAddressId" @change="applyAddress"><option :value="0">手动填写</option><option v-for="address in addresses" :key="address.id" :value="address.id">{{ address.label }} · {{ address.campus_zone }} {{ address.dorm_building }} {{ address.dorm_room }}</option></select></div>
        <div class="form-section"><span class="section-number">01</span><strong>取件信息</strong></div>
        <div class="field-grid">
          <div class="field">
            <label for="pickup-point">快递取件点 *</label>
            <input id="pickup-point" v-model.trim="form.pickup_point" required placeholder="如：菜鸟驿站东区" />
          </div>
          <div class="field">
            <label for="pickup-code">取件码 *</label>
            <div class="code-field">
              <input id="pickup-code" v-model.trim="form.pickup_code" :type="showCode ? 'text' : 'password'" minlength="3" maxlength="12" required placeholder="请输入短信中的取件码" />
              <button type="button" @click="showCode = !showCode">{{ showCode ? '隐藏' : '显示' }}</button>
            </div>
            <small class="field-help">请勿在备注中重复填写取件码</small>
          </div>
          <div class="field">
            <label for="expected-time">期望送达时间</label>
            <DateTimePicker id="expected-time" v-model="form.expected_delivery_at" />
          </div>
        </div>
        <div class="form-section"><span class="section-number">02</span><strong>送达位置</strong></div>
        <div class="field-grid">
          <div class="field">
            <label for="dorm-building">宿舍楼栋 *</label>
            <input id="dorm-building" v-model.trim="form.dorm_building" required placeholder="如：A3" />
          </div>
          <div class="field">
            <label for="dorm-room">寝室号 *</label>
            <input id="dorm-room" v-model.trim="form.dorm_room" required placeholder="如：406" />
          </div>
        </div>

        <div class="form-section"><span class="section-number">03</span><strong>包裹说明</strong></div>
        <div class="field-grid field-grid-compact">
          <div class="field field-note">
            <label for="order-note">给跑腿员的备注</label>
            <textarea id="order-note" v-model="form.note" placeholder="如：包裹较重，请提前联系我到楼门口交接" />
          </div>
          <div class="field">
            <label>特殊标签</label>
            <div class="tag-grid">
              <label class="tag-box">
                <span>易碎品</span>
                <input v-model="form.is_fragile" type="checkbox" />
              </label>
              <label class="tag-box">
                <span>大件包裹</span>
                <input v-model="form.is_large" type="checkbox" />
              </label>
            </div>
          </div>
        </div>

        <div class="submit-row">
          <button class="button-primary" type="submit" :disabled="submitting">{{ submitting ? '提交中…' : '发布代取订单' }}</button>
          <span>提交后，在「订单列表」可查看进度</span>
        </div>
      </form>

      <p v-if="message" class="result-text" :class="{ 'is-error': messageIsError }" role="status">{{ message }} <RouterLink v-if="!messageIsError" to="/user/orders">查看订单 →</RouterLink></p>
    </PanelCard>
    <aside class="order-aside">
      <div class="summary-card">
        <span class="summary-kicker">ORDER PREVIEW</span>
        <h3>本次代取预览</h3>
        <div class="route-preview"><span class="route-dot"></span><div><small>取件地点</small><strong>{{ form.pickup_point || '待填写取件点' }}</strong></div></div>
        <div class="route-line"></div>
        <div class="route-preview"><span class="route-dot destination"></span><div><small>送达地点</small><strong>{{ form.dorm_building || '楼栋' }} {{ form.dorm_room || '寝室' }}</strong></div></div>
        <div class="price-row"><span>参考服务费</span><strong>¥ {{ estimatedFee }}</strong></div>
        <p class="summary-note">普通件 {{ pricing.base_fee }} 元，大件加 {{ pricing.large_fee_extra }} 元。费用会随订单记录；此页面不收款。</p>
      </div>
      <div class="tip-card"><span>安全提醒</span><p>仅向已接单的跑腿员提供取件码。交接时请当面确认包裹，不要默认放在无人看管处。</p></div>
    </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { RouterLink } from 'vue-router'

import { createOrder, fetchAddresses, fetchPricing } from '../../api/modules/order'
import DateTimePicker from '../../components/common/DateTimePicker.vue'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'
import type { Pricing, SavedAddress } from '../../types'

const session = useSessionStore()
const addresses = ref<SavedAddress[]>([])
const pricing = ref<Pricing>({ base_fee: 3, large_fee_extra: 2 })
const selectedAddressId = ref(0)
const applyAddress = () => {
  const address = addresses.value.find(item => item.id === selectedAddressId.value)
  if (!address) return
  form.dorm_building = address.dorm_building
  form.dorm_room = address.dorm_room
}
onMounted(async () => {
  try {
    ;[addresses.value, pricing.value] = await Promise.all([fetchAddresses(session.studentId), fetchPricing()])
    const defaultAddress = addresses.value.find(item => item.is_default)
    if (defaultAddress) { selectedAddressId.value = defaultAddress.id; applyAddress() }
  } catch (error) { console.error(error) }
})

const form = reactive({
  user_id: session.studentId,
  pickup_point: '',
  dorm_building: '',
  dorm_room: '',
  pickup_code: '',
  note: '',
  expected_delivery_at: '',
  is_fragile: false,
  is_large: false,
})

const message = ref('')
const messageIsError = ref(false)
const submitting = ref(false)
const showCode = ref(false)
const estimatedFee = computed(() => pricing.value.base_fee + (form.is_large ? pricing.value.large_fee_extra : 0))

const submitOrder = async () => {
  if (submitting.value) return
  submitting.value = true
  message.value = ''
  try {
    const payload = {
      ...form,
      expected_delivery_at: form.expected_delivery_at ? new Date(form.expected_delivery_at).toISOString() : null,
    }
    const order = await createOrder(payload)
    await session.refresh()
    session.selectOrder(order.id)
    message.value = `订单 ${order.order_no} 已创建，当前状态：${order.status}`
    messageIsError.value = false
    form.pickup_code = ''
  } catch (error) {
    console.error(error)
    messageIsError.value = true
    message.value = '创建失败，请检查必填项或网络连接。'
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.order-layout { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1.2rem; align-items: start; }
.order-form { display: grid; gap: 1rem; }
.form-section { display: flex; align-items: center; gap: .65rem; margin: .2rem 0 -.2rem; color: #343e42; font-size: .92rem; }
.section-number { display: grid; place-items: center; width: 24px; height: 24px; border-radius: 8px; color: #a96043; background: var(--accent-soft); font-size: .69rem; font-weight: 800; }
.field-grid-compact { align-items: start; }
.field-note :deep(textarea) { min-height: 96px; }
.field-help { color: #8a9d8f; font-size: .75rem; }
.code-field { display: flex; align-items: center; position: relative; }
.code-field input { padding-right: 3.5rem; }
.code-field button { position: absolute; right: .55rem; padding: .3rem; color: var(--primary); background: transparent; font-size: .78rem; font-weight: 700; }
.tag-grid { display: grid; gap: .55rem; }
.tag-box { display: flex; align-items: center; justify-content: space-between; min-height: 45px; padding: .64rem .82rem; border-radius: 12px; border: 1px solid var(--line); background: #fff; }
.tag-box span { color: var(--text); font-size: .86rem; font-weight: 600; }
.tag-box input { width: 18px; height: 18px; margin: 0; accent-color: var(--primary); }
.submit-row { display: flex; align-items: center; flex-wrap: wrap; gap: .85rem; margin-top: .2rem; }
.submit-row span { color: var(--text-soft); font-size: .77rem; }
.result-text { margin: 1rem 0 0; padding: .8rem 1rem; border-radius: 12px; color: #186b49; background: #eaf7ed; font-weight: 650; }
.result-text.is-error { color: #a54439; background: #fff0ec; }
.result-text a { margin-left: .7rem; color: #a96043; text-decoration: underline; }
.order-aside { display: grid; grid-template-columns: minmax(0, 1fr); gap: 1rem; }
.summary-card { padding: 1.35rem; border-radius: var(--radius-lg); background: #fff; border: 1px solid var(--line); box-shadow: var(--shadow); }
.summary-kicker { color: #b96748; font-size: .68rem; font-weight: 800; letter-spacing: .13em; }
.summary-card h3 { margin: .4rem 0 1.5rem; font-size: 1.05rem; }
.route-preview { display: flex; align-items: flex-start; gap: .8rem; }
.route-preview small, .route-preview strong { display: block; }
.route-preview small { margin-bottom: .2rem; color: #8a9b8e; font-size: .75rem; }
.route-preview strong { color: #354248; font-size: .87rem; overflow-wrap: anywhere; }
.route-dot { width: 11px; height: 11px; margin-top: .26rem; flex: none; border: 3px solid var(--primary); border-radius: 50%; }
.route-dot.destination { border-color: var(--accent); }
.route-line { height: 32px; margin: 3px 0 3px 5px; border-left: 1px dashed #d5d9d7; }
.price-row { display: flex; align-items: center; justify-content: space-between; margin-top: 1.5rem; padding-top: 1.1rem; border-top: 1px dashed var(--line); font-size: .82rem; color: var(--text-soft); }
.price-row strong { color: var(--text); font-size: 1.4rem; }
.summary-note { margin: .8rem 0 0; color: #9aa99d; font-size: .73rem; line-height: 1.65; }
.tip-card { padding: 1.15rem 1.25rem; border-radius: 18px; background: #fff6f0; border: 1px solid #f4e7de; color: #805b4d; }
.tip-card span { font-size: .8rem; font-weight: 800; }
.tip-card p { margin: .5rem 0 0; font-size: .78rem; line-height: 1.65; }
</style>
