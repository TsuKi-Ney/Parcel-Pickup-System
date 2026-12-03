<template>
  <div class="date-time-picker">
    <button
      :id="id"
      ref="triggerRef"
      type="button"
      class="date-trigger"
      :class="{ empty: !modelValue }"
      aria-haspopup="dialog"
      @click="openPicker"
    >
      <span>{{ displayValue }}</span>
      <svg aria-hidden="true" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="5" width="18" height="16" rx="2" />
        <path d="M7 3v4M17 3v4M3 10h18" />
      </svg>
    </button>
    <Teleport to="body">
      <div v-if="open" class="picker-backdrop" @click.self="closePicker">
        <div ref="dialogRef" class="picker-dialog" role="dialog" aria-modal="true" aria-label="选择日期和时间" tabindex="-1" @keydown.esc="closePicker">
          <div class="picker-heading">
            <div><span class="picker-kicker">日期与时间</span><h3>选择时间</h3></div>
            <button type="button" class="close-button" aria-label="关闭日历" @click="closePicker">×</button>
          </div>
          <div class="month-bar">
            <strong>{{ cursorYear }} 年 {{ cursorMonth + 1 }} 月</strong>
            <div class="month-actions">
              <button type="button" aria-label="上个月" @click="shiftMonth(-1)">‹</button>
              <button type="button" aria-label="下个月" @click="shiftMonth(1)">›</button>
            </div>
          </div>
          <div class="calendar-grid">
            <span v-for="dayName in weekdays" :key="dayName" class="weekday">{{ dayName }}</span>
            <span v-for="n in leadingDays" :key="`empty-${n}`" class="blank-day"></span>
            <button
              v-for="day in monthDays"
              :key="day"
              type="button"
              class="day-button"
              :class="{ selected: selectedDate === dateForDay(day), today: todayString === dateForDay(day) }"
              :aria-label="`${cursorYear}年${cursorMonth + 1}月${day}日`"
              :aria-pressed="selectedDate === dateForDay(day)"
              @click="selectedDate = dateForDay(day)"
            >{{ day }}</button>
          </div>
          <div class="time-row">
            <span>具体时间</span>
            <div class="time-selects">
              <select v-model.number="hour" aria-label="小时">
                <option v-for="n in 24" :key="n - 1" :value="n - 1">{{ pad(n - 1) }}</option>
              </select>
              <b>:</b>
              <select v-model.number="minute" aria-label="分钟">
                <option v-for="n in 60" :key="n - 1" :value="n - 1">{{ pad(n - 1) }}</option>
              </select>
            </div>
          </div>
          <div class="picker-footer">
            <button type="button" class="text-action" @click="clearValue">清空</button>
            <button type="button" class="text-action" @click="selectToday">今天</button>
            <button type="button" class="confirm-action" @click="confirmValue">确定</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'

const props = withDefaults(defineProps<{ modelValue: string; id?: string; placeholder?: string }>(), {
  placeholder: '选择日期和时间',
})
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()
const weekdays = ['一', '二', '三', '四', '五', '六', '日']
const pad = (value: number) => String(value).padStart(2, '0')
const localDate = (date: Date) => `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
const todayString = computed(() => localDate(new Date()))
const displayValue = computed(() => {
  if (!props.modelValue) return props.placeholder
  const match = props.modelValue.match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/)
  return match ? `${match[1]}年${Number(match[2])}月${Number(match[3])}日  ${match[4]}:${match[5]}` : props.modelValue
})

const open = ref(false)
const triggerRef = ref<HTMLButtonElement | null>(null)
const dialogRef = ref<HTMLDivElement | null>(null)
const cursorYear = ref(new Date().getFullYear())
const cursorMonth = ref(new Date().getMonth())
const selectedDate = ref('')
const hour = ref(12)
const minute = ref(0)
const leadingDays = computed(() => (new Date(cursorYear.value, cursorMonth.value, 1).getDay() + 6) % 7)
const monthDays = computed(() => new Date(cursorYear.value, cursorMonth.value + 1, 0).getDate())
const dateForDay = (day: number) => `${cursorYear.value}-${pad(cursorMonth.value + 1)}-${pad(day)}`

const openPicker = async () => {
  const parsed = props.modelValue.match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/)
  const now = new Date()
  selectedDate.value = parsed ? `${parsed[1]}-${parsed[2]}-${parsed[3]}` : localDate(now)
  cursorYear.value = parsed ? Number(parsed[1]) : now.getFullYear()
  cursorMonth.value = parsed ? Number(parsed[2]) - 1 : now.getMonth()
  hour.value = parsed ? Number(parsed[4]) : now.getHours()
  minute.value = parsed ? Number(parsed[5]) : now.getMinutes()
  open.value = true
  await nextTick()
  dialogRef.value?.focus()
}
const closePicker = () => { open.value = false; nextTick(() => triggerRef.value?.focus()) }
const shiftMonth = (offset: number) => {
  const date = new Date(cursorYear.value, cursorMonth.value + offset, 1)
  cursorYear.value = date.getFullYear()
  cursorMonth.value = date.getMonth()
}
const selectToday = () => {
  const now = new Date()
  selectedDate.value = localDate(now)
  cursorYear.value = now.getFullYear()
  cursorMonth.value = now.getMonth()
  hour.value = now.getHours()
  minute.value = now.getMinutes()
}
const clearValue = () => { emit('update:modelValue', ''); closePicker() }
const confirmValue = () => {
  if (!selectedDate.value) return
  emit('update:modelValue', `${selectedDate.value}T${pad(hour.value)}:${pad(minute.value)}`)
  closePicker()
}
</script>

<style scoped>
.date-time-picker { width: 100%; }
.date-trigger { width: 100%; min-height: 44px; display: flex; align-items: center; justify-content: space-between; gap: .8rem; padding: .76rem .9rem; border: 1px solid var(--line); border-radius: 12px; color: var(--text); background: #fff; text-align: left; font-weight: 500; }
.date-trigger.empty { color: #9ba6a5; }
.date-trigger svg { flex: none; color: #7e8b8f; }
.date-trigger:hover { border-color: #b9c4c5; }
.picker-backdrop { position: fixed; z-index: 1000; inset: 0; display: grid; place-items: center; padding: 1rem; background: rgba(28, 39, 44, .38); }
.picker-dialog { width: min(100%, 370px); max-height: min(92dvh, 650px); overflow-y: auto; padding: 1.25rem; border: 1px solid #e5e8e7; border-radius: 20px; background: #fff; box-shadow: 0 24px 70px rgba(23, 38, 44, .22); outline: none; }
.picker-heading, .month-bar, .month-actions, .time-row, .time-selects, .picker-footer { display: flex; align-items: center; }
.picker-heading, .month-bar, .time-row { justify-content: space-between; }
.picker-kicker { color: #bb7659; font-size: .72rem; font-weight: 750; }
.picker-heading h3 { margin: .18rem 0 0; color: var(--text); font-size: 1.12rem; }
.close-button, .month-actions button { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 9px; background: #f5f6f5; color: #657174; font-size: 1.4rem; line-height: 1; }
.close-button:hover, .month-actions button:hover { background: #eceeed; }
.month-bar { margin: 1.35rem 0 .75rem; }
.month-bar strong { font-size: .95rem; }
.month-actions { gap: .35rem; }
.calendar-grid { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: .3rem; }
.weekday, .blank-day, .day-button { display: grid; place-items: center; height: 38px; }
.weekday { color: #98a2a2; font-size: .75rem; }
.day-button { border-radius: 10px; background: transparent; color: #394347; font-size: .85rem; }
.day-button:hover { background: #f3f4f3; }
.day-button.today:not(.selected) { color: #bd7557; font-weight: 750; }
.day-button.selected { color: #fff; background: var(--primary); font-weight: 750; }
.time-row { margin-top: 1rem; padding: 1rem 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); color: #4b585c; font-size: .85rem; font-weight: 650; }
.time-selects { gap: .35rem; }.time-selects b { color: #849194; }
.time-selects select { width: 66px; min-height: 36px; padding: 0 .45rem; border: 1px solid var(--line); border-radius: 9px; background: #fafaf9; color: var(--text); text-align: center; font: inherit; }
.picker-footer { justify-content: flex-end; gap: .4rem; padding-top: 1rem; }
.picker-footer button { min-height: 36px; padding: .45rem .75rem; border-radius: 9px; font-size: .82rem; font-weight: 700; }
.text-action { color: #6b7678; background: transparent; }.text-action:hover { background: #f4f5f4; }
.confirm-action { min-width: 72px; margin-left: auto; color: #fff; background: var(--primary); }.confirm-action:hover { background: var(--primary-strong); }
</style>
