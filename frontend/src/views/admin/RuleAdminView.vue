<template>
  <div class="page-shell">
    <PageHero
      eyebrow="运营设置"
      title="服务规则"
      description="维护超时判定、投诉时限和服务费预估。"
    />

    <div class="grid-two">
      <PanelCard title="更新规则">
        <form class="page-shell" @submit.prevent="submitRule">
          <div class="field-grid">
            <div class="field">
              <label for="rule-key">规则项目</label>
              <select id="rule-key" v-model="form.key" @change="selectRule"><option value="timeout_minutes">订单超时宽限（分钟）</option><option value="complaint_sla_hours">投诉处理时限（小时）</option><option value="base_fee">普通件预估服务费（元）</option><option value="large_fee_extra">大件附加费（元）</option></select>
            </div>
            <div class="field">
              <label for="rule-value">数值</label>
              <input id="rule-value" v-model="form.value" type="number" min="0" max="10080" required />
            </div>
          </div>
          <div class="field">
            <label>说明</label>
            <textarea v-model="form.description" />
          </div>
          <button class="button-primary" type="submit">保存规则</button>
          <p v-if="message" role="status">{{ message }}</p>
        </form>
      </PanelCard>

      <PanelCard title="规则列表">
        <div v-for="rule in visibleRules" :key="rule.id" class="feedback-item">
          <strong>{{ ruleLabels[rule.key] || rule.key }}</strong>
          <p>{{ rule.value }}</p>
          <span class="muted">{{ rule.description || '暂无说明' }}</span>
          <button class="button-secondary" type="button" @click="form.key = rule.key; selectRule()">编辑</button>
        </div>
      </PanelCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'

import { fetchRules, updateRule } from '../../api/modules/admin'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { RuleConfig } from '../../types'

const form = reactive({
  key: 'timeout_minutes',
  value: '45',
  description: '默认超时判定时间',
})

const rules = ref<RuleConfig[]>([])
const ruleLabels: Record<string, string> = { timeout_minutes: '订单超时宽限（分钟）', complaint_sla_hours: '投诉处理时限（小时）', base_fee: '普通件预估服务费（元）', large_fee_extra: '大件附加费（元）' }
const visibleRules = computed(() => rules.value.filter(rule => rule.key in ruleLabels))
const selectRule = () => {
  const rule = rules.value.find(item => item.key === form.key)
  form.value = rule?.value ?? ''
  form.description = rule?.description ?? ''
}
const message = ref('')

const loadRules = async () => {
  rules.value = await fetchRules()
  selectRule()
}

const submitRule = async () => {
  try {
    await updateRule(form.key, form.value, form.description)
    await loadRules()
    message.value = '规则已保存。'
  } catch (error) {
    console.error(error)
    message.value = '保存规则失败，请检查输入。'
  }
}

onMounted(async () => {
  try {
    await loadRules()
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
  margin: 0.35rem 0;
}
</style>
