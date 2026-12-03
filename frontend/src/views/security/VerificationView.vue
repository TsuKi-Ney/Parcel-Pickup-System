<template>
  <div class="page-shell">
    <PageHero
      eyebrow="身份信息"
      title="我的身份资料"
      description="查看和提交个人资料。资料变更后由管理员重新审核。"
    />

    <PanelCard title="学生资料" :description="session.user?.verified ? '当前状态：已审核' : '当前状态：待审核'">
      <form class="page-shell" @submit.prevent="submitVerification">
        <div class="field-grid">
          <div class="field">
            <label>姓名</label>
            <input v-model="form.name" />
          </div>
          <div class="field">
            <label>学号</label>
            <input v-model="form.student_id" />
          </div>
          <div class="field">
            <label>校园卡号</label>
            <input v-model="form.campus_card_no" />
          </div>
          <div class="field">
            <label>手机号</label>
            <input v-model="form.phone" />
          </div>
          <div class="field">
            <label>宿舍楼栋</label>
            <input v-model="form.dorm_building" />
          </div>
          <div class="field">
            <label>寝室号</label>
            <input v-model="form.dorm_room" />
          </div>
        </div>
        <button class="button-primary" type="submit">提交资料</button>
      </form>

      <p v-if="resultText" class="result-text">{{ resultText }}</p>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'

import { verifyIdentity } from '../../api/modules/security'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const form = reactive({
  name: session.user?.name ?? '',
  student_id: session.user?.student_id ?? '',
  campus_card_no: session.user?.campus_card_no ?? '',
  phone: session.user?.phone ?? '',
  role: 'student',
  dorm_building: 'A3',
  dorm_room: '406',
})

const resultText = ref('')

const submitVerification = async () => {
  try {
    const result = await verifyIdentity(form)
    await session.refresh()
    resultText.value = result.verified ? '资料已审核通过。' : '资料已提交，等待管理员审核。'
  } catch (error) {
    console.error(error)
    resultText.value = '提交失败，请检查学号、校园卡号和手机号是否与当前账号一致。'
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
