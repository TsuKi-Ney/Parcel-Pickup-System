<template>
  <div class="page-shell">
    <PageHero
      eyebrow="取件安全"
      title="取件码与核验"
      :description="session.role === 'runner' ? '查看已接订单取件码，向同学发起取件核验。' : '输入跑腿员提供的核验码，确认包裹已取出。'"
    />

    <PanelCard v-if="!session.activeOrder" title="尚未选择订单" description="请先选择一笔订单继续处理。">
      <RouterLink class="button-secondary" :to="session.role === 'runner' ? '/runner/pool' : '/user/orders'">选择订单</RouterLink>
    </PanelCard>
    <div v-else class="page-shell">
      <PanelCard v-if="session.role === 'runner'" title="查看真实取件码" description="查看时会记录访问日志，并返回 15 分钟可见期限。">
        <form class="page-shell" @submit.prevent="submitReveal">
          <p class="muted">订单 {{ session.activeOrder.order_no }} · {{ session.activeOrder.status }}</p>
          <button class="button-primary" type="submit">查看取件码</button>
        </form>

        <p v-if="revealedCode" class="result-text">取件码：{{ revealedCode }}</p>
      </PanelCard>

      <PanelCard v-if="session.role === 'runner'" title="发起取件核验" description="生成一次性核验码后，请交给下单同学确认。">
        <div class="page-shell">
          <button class="button-secondary" type="button" :disabled="session.activeOrder.status !== '待取件'" @click="generateCode">生成临时核验码</button>
          <p v-if="verificationMessage" class="result-text">{{ verificationMessage }}</p>
        </div>
      </PanelCard>
      <PanelCard v-if="session.role === 'student'" title="确认取件" description="核对跑腿员提供的临时核验码，确认包裹已被取出。">
        <div class="page-shell">
          <div class="field">
            <label for="confirm-code">临时核验码</label>
            <input id="confirm-code" v-model.trim="confirmCode" inputmode="numeric" placeholder="请输入跑腿员提供的核验码" />
          </div>
          <button class="button-primary" type="button" :disabled="!confirmCode || session.activeOrder.status !== '待取件'" @click="submitConfirm">确认取件</button>
          <p v-if="verificationMessage" class="result-text">{{ verificationMessage }}</p>
          <RouterLink v-if="session.activeOrder.status === '已取件'" to="/user/orders">查看订单进度 →</RouterLink>
        </div>
      </PanelCard>
    </div>

    <PanelCard v-if="session.activeOrder" title="访问日志查询" description="支持按访问者、访问角色和时间范围筛选。">
      <form class="log-filter" @submit.prevent="loadLogs">
        <div class="filter-grid">
        <div class="field">
          <label>筛选访问者 ID</label>
          <input v-model.number="logFilters.filter_actor_id" type="number" />
        </div>
        <div class="field">
          <label>筛选访问角色</label>
          <select v-model="logFilters.filter_actor_role">
            <option value="">全部</option>
            <option value="student">学生</option>
            <option value="runner">跑腿员</option>
            <option value="admin">管理员</option>
          </select>
        </div>
        <div class="field">
          <label>开始时间</label>
          <DateTimePicker v-model="logFilters.start_time" />
        </div>
        <div class="field">
          <label>结束时间</label>
          <DateTimePicker v-model="logFilters.end_time" />
        </div>
        </div>
        <div class="filter-actions">
          <span>不填时间表示查询全部记录</span>
          <button class="button-secondary" type="submit">查询日志</button>
        </div>
      </form>

      <div v-for="log in accessLogs" :key="log.id" class="log-item">
        <strong>{{ log.action }}</strong>
        <p>访问者：{{ log.actor_id }} / {{ log.actor_role }}</p>
        <span class="muted">访问时间：{{ log.created_at }}，可见截止：{{ log.visible_until }}</span>
      </div>
    </PanelCard>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'

import { confirmTempCode, fetchAccessLogs, issueTempCode, revealPickupCode } from '../../api/modules/security'
import DateTimePicker from '../../components/common/DateTimePicker.vue'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { AccessLog } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()
const revealForm = reactive({ order_id: session.activeOrderId })

const logFilters = reactive({
  filter_actor_id: undefined as number | undefined,
  filter_actor_role: '',
  start_time: '',
  end_time: '',
})

const revealedCode = ref('')
const confirmCode = ref('')
const verificationMessage = ref('')
const accessLogs = ref<AccessLog[]>([])
watch(() => session.activeOrderId, (id) => { revealForm.order_id = id; revealedCode.value = ''; confirmCode.value = ''; accessLogs.value = [] })

const loadLogs = async () => {
  accessLogs.value = await fetchAccessLogs(revealForm.order_id, session.user!.id, session.role!, {
    filter_actor_id: logFilters.filter_actor_id || undefined,
    filter_actor_role: logFilters.filter_actor_role || undefined,
    start_time: logFilters.start_time ? new Date(logFilters.start_time).toISOString() : undefined,
    end_time: logFilters.end_time ? new Date(logFilters.end_time).toISOString() : undefined,
  })
}

const submitReveal = async () => {
  try {
    const result = await revealPickupCode(revealForm.order_id, {
      actor_id: session.user!.id,
      actor_role: session.role!,
    })
    revealedCode.value = `${result.pickup_code}（可见至 ${result.visible_until}）`
    await loadLogs()
  } catch (error) {
    console.error(error)
    revealedCode.value = '查看失败，请确认当前账号与订单存在关联并已满足查看条件。'
  }
}

const generateCode = async () => {
  try {
    const result = await issueTempCode(revealForm.order_id, {
      actor_id: session.user!.id,
      actor_role: session.role!,
    })
    verificationMessage.value = `临时核验码：${result.verification_code}，失效时间：${result.expires_at}`
    await loadLogs()
  } catch (error) {
    console.error(error)
    verificationMessage.value = '生成失败，只有已接单的跑腿员才可以发起临时核验码。'
  }
}

const submitConfirm = async () => {
  try {
    await confirmTempCode(revealForm.order_id, {
      actor_id: session.user!.id,
      actor_role: session.role!,
      code: confirmCode.value,
    })
    verificationMessage.value = '取件核验成功，订单已更新为「已取件」。'
    await session.refresh()
    await loadLogs()
  } catch (error) {
    console.error(error)
    verificationMessage.value = '确认失败，请使用当前有效的临时核验码完成验证。'
  }
}
</script>

<style scoped>
.result-text {
  margin-top: 1rem;
  color: var(--primary);
  font-weight: 700;
}

.log-filter { display: grid; gap: 1rem; }
.filter-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .85rem; }
.filter-actions { display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding-top: .85rem; border-top: 1px solid var(--line); }
.filter-actions span { color: #939fa1; font-size: .78rem; }
.filter-actions .button-secondary { min-width: 120px; }
@media (max-width: 700px) { .filter-grid { grid-template-columns: 1fr; }.filter-actions { align-items: flex-start; flex-direction: column; } }

.log-item + .log-item {
  margin-top: 0.9rem;
  padding-top: 0.9rem;
  border-top: 1px solid var(--line);
}

.log-item p {
  margin: 0.35rem 0;
}
</style>
