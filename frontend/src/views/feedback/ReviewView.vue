<template>
  <div class="page-shell">
    <PageHero
      eyebrow="服务反馈"
      title="订单评价"
      description="从配送速度、服务态度和包裹完整性三个方面评价。"
    />

    <PanelCard v-if="!session.activeOrder" title="尚未选择订单" description="从订单列表选择已送达订单后，可提交评价。">
      <RouterLink class="button-secondary" to="/user/orders">前往订单列表</RouterLink>
    </PanelCard>
    <div v-else class="grid-two">
      <PanelCard title="新增评价">
        <form class="page-shell" @submit.prevent="submitReview">
          <p class="muted">订单 {{ session.activeOrder.order_no }} · {{ session.activeOrder.status }}</p>
          <div class="field-grid">
            <div class="field">
              <label>配送速度</label>
              <input v-model.number="form.score_speed" type="number" min="1" max="5" />
            </div>
            <div class="field">
              <label>服务态度</label>
              <input v-model.number="form.score_attitude" type="number" min="1" max="5" />
            </div>
            <div class="field">
              <label>包裹完整性</label>
              <input v-model.number="form.score_integrity" type="number" min="1" max="5" />
            </div>
          </div>
          <div class="field">
            <label>文字评价</label>
            <textarea v-model="form.content" />
          </div>
          <button class="button-primary" type="submit" :disabled="session.activeOrder.status !== '已送达' || session.reviewedOrderIds.includes(session.activeOrderId)">{{ session.reviewedOrderIds.includes(session.activeOrderId) ? '已评价' : '提交评价' }}</button>
          <p v-if="message" role="status">{{ message }}</p>
          <RouterLink v-if="session.reviewedOrderIds.includes(session.activeOrderId)" to="/feedback/credit">查看评价记录 →</RouterLink>
        </form>
      </PanelCard>

      <PanelCard title="历史评价">
        <div v-for="review in reviews" :key="review.id" class="feedback-item">
          <strong>订单 #{{ review.order_id }}</strong>
          <p>速度 {{ review.score_speed }} / 态度 {{ review.score_attitude }} / 完整性 {{ review.score_integrity }}</p>
          <span class="muted">{{ review.content || '暂无文字评价' }}</span>
        </div>
      </PanelCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { createReview, fetchReviews } from '../../api/modules/feedback'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { Review } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const form = reactive({
  order_id: session.activeOrderId,
  user_id: session.studentId,
  runner_id: session.activeOrder?.runner_id ?? 0,
  score_speed: 5,
  score_attitude: 5,
  score_integrity: 5,
  content: '',
})

const reviews = ref<Review[]>([])
const message = ref('')
watch(() => session.activeOrderId, (id) => { form.order_id = id; form.runner_id = session.activeOrder?.runner_id ?? 0 })

const loadReviews = async () => {
  reviews.value = (await fetchReviews()).filter((review) => review.user_id === session.studentId)
}

const submitReview = async () => {
  try {
    await createReview(form)
    await loadReviews()
    await session.refresh()
    message.value = '评价已提交，跑腿员信用分已更新。'
  } catch (error) {
    console.error(error)
    message.value = '评价失败：请确认订单已送达且尚未评价。'
  }
}

onMounted(async () => {
  try {
    await loadReviews()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.feedback-item + .feedback-item {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--line);
}

.feedback-item p {
  margin: 0.4rem 0;
}
</style>
