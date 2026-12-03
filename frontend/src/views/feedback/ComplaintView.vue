<template>
  <div class="page-shell">
    <PageHero
      eyebrow="问题反馈"
      title="投诉与处理"
      :description="session.role === 'admin' ? '查看学生反馈，跟进处理进度。' : '反馈错送、丢件或超时等问题，查看处理进度。'"
    />

    <PanelCard v-if="session.role === 'student' && !session.activeOrder" title="尚未选择订单" description="从订单列表选择相关订单后，可发起新投诉。历史投诉仍可在下方查看。">
      <RouterLink class="button-secondary" to="/user/orders">前往订单列表</RouterLink>
    </PanelCard>
    <div class="page-shell">
      <PanelCard v-if="session.role === 'student' && session.activeOrder" title="发起投诉" description="投诉记录将与订单绑定，便于后续责任追踪。">
        <form class="page-shell" @submit.prevent="submitComplaint">
          <p class="muted">关联订单：{{ session.activeOrder.order_no }}</p>
          <div class="field-grid">
            <div class="field">
              <label>投诉类型</label>
              <select v-model="form.complaint_type" required><option value="" disabled>请选择类型</option><option value="超时送达">超时送达</option><option value="错送">错送</option><option value="包裹损坏">包裹损坏</option><option value="丢件">丢件</option><option value="其他">其他</option></select>
            </div>
          </div>
          <div class="field">
            <label>问题描述</label>
            <textarea v-model.trim="form.description" required placeholder="请描述发生的问题、时间和期望的处理方式" />
          </div>
          <button class="button-primary" type="submit">提交投诉</button>
          <p v-if="message" role="status">{{ message }}</p>
        </form>
      </PanelCard>

      <PanelCard title="投诉记录">
        <div v-for="item in complaints" :key="item.id" class="feedback-item">
          <strong>{{ item.complaint_type }}</strong><span v-if="item.is_overdue" class="overdue-tag">已超时</span>
          <p class="muted">{{ item.order_no || `订单 #${item.order_id}` }} · {{ item.student_name || '同学' }} · 提交于 {{ item.created_at }}</p>
          <p>{{ item.description }}</p>
          <span class="muted">当前状态：{{ item.status }}</span>
          <p v-if="item.sla_deadline" class="muted">处理时限：{{ item.sla_deadline }}</p>
          <p v-if="item.handler_note" class="muted">处理备注：{{ item.handler_note }}</p>
          <div v-if="session.role === 'admin' && item.status !== '已处理'" class="action-row">
            <input v-model.trim="notes[item.id]" aria-label="处理说明" placeholder="填写核实情况和处理说明" />
            <button class="button-secondary" type="button" @click="handleComplaint(item.id, '处理中')">标记处理中</button>
            <button class="button-secondary" type="button" @click="handleComplaint(item.id, '已处理')">标记已处理</button>
          </div>
        </div>
      </PanelCard>
    </div>
    <p v-if="session.role === 'admin' && message" role="status">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { createComplaint, fetchComplaints, updateComplaint } from '../../api/modules/feedback'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { Complaint } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const form = reactive({
  order_id: session.activeOrderId,
  user_id: session.studentId,
  complaint_type: '',
  description: '',
})

const complaints = ref<Complaint[]>([])
const notes = reactive<Record<number, string>>({})
const message = ref('')
watch(() => session.activeOrderId, (id) => { form.order_id = id })

const loadComplaints = async () => {
  complaints.value = await fetchComplaints()
  for (const complaint of complaints.value) if (!(complaint.id in notes)) notes[complaint.id] = complaint.handler_note ?? ''
}

const submitComplaint = async () => {
  try {
    await createComplaint(form)
    await loadComplaints()
    await session.refresh()
    message.value = '投诉已提交，可在下方查看处理进度。'
  } catch (error) {
    console.error(error)
    message.value = '投诉失败，请确认订单属于当前账号。'
  }
}

const handleComplaint = async (complaintId: number, status: string) => {
  if (!notes[complaintId]?.trim()) { message.value = '请先填写处理说明。'; return }
  try {
    await updateComplaint(complaintId, { status, handler_note: notes[complaintId] })
    await loadComplaints()
    message.value = `投诉已标记为${status}。`
  } catch (error) {
    console.error(error)
    message.value = '更新投诉状态失败。'
  }
}

onMounted(async () => {
  try {
    await loadComplaints()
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

.action-row {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.75rem;
}
.action-row input { flex: 1; min-width: 220px; }
.overdue-tag { margin-left: .5rem; color: #b05b42; font-size: .78rem; font-weight: 700; }
</style>
