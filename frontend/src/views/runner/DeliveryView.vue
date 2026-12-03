<template>
  <div class="page-shell">
    <PageHero
      eyebrow="履约进度"
      title="配送进度"
      description="取件核验后更新配送状态；送达时请提交交接凭证。"
    />

    <PanelCard v-if="!session.activeOrder" title="尚未选择订单" description="从我的配送选择已取件的订单后，可开始配送。">
      <RouterLink class="button-secondary" to="/runner/pool">前往我的配送</RouterLink>
    </PanelCard>
    <PanelCard v-else title="状态更新">
      <form class="page-shell" @submit.prevent="submitStatus">
        <p class="muted">订单 {{ session.activeOrder.order_no }} · {{ session.activeOrder.status }}</p>
        <button class="button-primary" type="submit" :disabled="session.activeOrder.status !== '已取件'">开始配送</button>
      </form>

      <p v-if="message" class="result-text">{{ message }}</p>
      <RouterLink v-if="session.activeOrder.status === '配送中'" to="/delivery/sign">前往送达签收 →</RouterLink>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { updateRunnerStatus } from '../../api/modules/runner'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const form = reactive({
  runner_id: session.runnerId,
  order_id: session.activeOrderId,
  status: '配送中',
})

const message = ref('')
watch(() => session.activeOrderId, (id) => { form.order_id = id })

const submitStatus = async () => {
  try {
    const order = await updateRunnerStatus(form.order_id, form.runner_id, form.status)
    await session.refresh()
    message.value = `订单 ${order.order_no} 已进入配送中。`
  } catch (error) {
    console.error(error)
    message.value = '状态更新失败，请确认当前跑腿员存在进行中的订单。'
  }
}
</script>

<style scoped>
.result-text {
  margin-top: 1rem;
  color: var(--primary);
  font-weight: 700;
}
</style>
