<template>
  <div class="page-shell">
    <PageHero eyebrow="跑腿员资料" title="我的服务资格" description="查看审核状态；资料变更后需管理员重新审核，审核通过方可接单。" />
    <PanelCard title="账号资料" :description="session.user?.verified ? '当前状态：已审核，可接单' : '当前状态：待审核，暂不可接单'">
      <form class="profile-form" @submit.prevent="submit">
        <div class="field"><label for="runner-name">姓名</label><input id="runner-name" v-model.trim="form.name" required /></div>
        <div class="field"><label for="runner-id">工作账号</label><input id="runner-id" :value="session.user?.student_id" disabled /></div>
        <div class="field"><label for="runner-card">校园卡号</label><input id="runner-card" v-model.trim="form.campus_card_no" required /></div>
        <div class="field"><label for="runner-phone">联系电话</label><input id="runner-phone" v-model.trim="form.phone" required /></div>
        <button class="button-primary" type="submit">提交资料</button>
        <p v-if="message" role="status">{{ message }}</p>
      </form>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { submitRunnerProfile } from '../../api/modules/security'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const form = reactive({ name: session.user?.name ?? '', campus_card_no: session.user?.campus_card_no ?? '', phone: session.user?.phone ?? '' })
const message = ref('')
const submit = async () => {
  try {
    const result = await submitRunnerProfile(form)
    await session.refresh()
    message.value = result.verified ? '资料已审核通过。' : '资料已提交，等待管理员审核。'
  } catch (error) {
    console.error(error)
    message.value = '提交失败，请核对校园卡号和联系电话。'
  }
}
</script>

<style scoped>.profile-form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .9rem; max-width: 760px; }.profile-form button,.profile-form p { grid-column: 1 / -1; }@media (max-width: 640px) {.profile-form { grid-template-columns: 1fr; }}</style>
