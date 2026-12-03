<template>
  <div class="page-shell">
    <PageHero
      eyebrow="常用信息"
      title="收件地址"
      description="管理常用校区、楼栋和寝室信息，减少重复填写。"
    />

    <div class="grid-two">
      <PanelCard :title="editingId ? '编辑常用地址' : '新增常用地址'" description="支持楼栋、寝室号和补充说明。">
        <form class="page-shell" @submit.prevent="submitAddress">
          <div class="field-grid">
            <div class="field">
              <label>地址标签</label>
              <input v-model="form.label" placeholder="如：本人宿舍" />
            </div>
            <div class="field">
              <label>校区</label>
              <input v-model="form.campus_zone" />
            </div>
            <div class="field">
              <label>楼栋</label>
              <input v-model="form.dorm_building" />
            </div>
            <div class="field">
              <label>寝室号</label>
              <input v-model="form.dorm_room" />
            </div>
            <div class="field">
              <label>附加说明</label>
              <input v-model="form.detail" />
            </div>
          </div>
          <label class="default-toggle"><input v-model="form.is_default" type="checkbox" />设为默认地址</label>
          <div class="address-actions"><button class="button-primary" type="submit">保存地址</button><button v-if="editingId" class="button-secondary" type="button" @click="resetForm">取消编辑</button></div>
          <p v-if="message" role="status">{{ message }}</p>
        </form>
      </PanelCard>

      <PanelCard title="常用地址列表">
        <div v-for="address in addresses" :key="address.id" class="address-item">
          <strong>{{ address.label }}</strong>
          <p>{{ address.campus_zone }} / {{ address.dorm_building }} {{ address.dorm_room }}</p>
          <span class="muted">{{ address.detail || '暂无附加说明' }}</span>
          <p class="muted">{{ address.is_default ? '默认地址' : '' }}</p>
          <div class="address-actions"><button class="button-secondary" type="button" @click="editAddress(address)">编辑</button><button class="button-secondary" type="button" @click="removeAddress(address)">删除</button></div>
        </div>
      </PanelCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'

import { createAddress, deleteAddress, fetchAddresses, updateAddress } from '../../api/modules/order'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { SavedAddress } from '../../types'
import { useSessionStore } from '../../stores/session'

const session = useSessionStore()

const form = reactive({
  user_id: session.studentId,
  label: '本人宿舍',
  campus_zone: '主校区',
  dorm_building: 'A3',
  dorm_room: '406',
  detail: '电梯口右转',
  is_default: true,
})

const addresses = ref<SavedAddress[]>([])
const editingId = ref(0)
const message = ref('')

const loadAddresses = async () => {
  addresses.value = await fetchAddresses(session.studentId)
}

const submitAddress = async () => {
  try {
    if (editingId.value) await updateAddress(editingId.value, form)
    else await createAddress(form)
    await loadAddresses()
    resetForm()
    message.value = '地址已保存。'
  } catch (error) {
    console.error(error)
    message.value = '保存失败，请检查地址信息。'
  }
}

const resetForm = () => {
  editingId.value = 0
  form.label = ''; form.campus_zone = '主校区'; form.dorm_building = ''; form.dorm_room = ''; form.detail = ''; form.is_default = false
}
const editAddress = (address: SavedAddress) => {
  editingId.value = address.id
  form.label = address.label; form.campus_zone = address.campus_zone; form.dorm_building = address.dorm_building; form.dorm_room = address.dorm_room; form.detail = address.detail ?? ''; form.is_default = address.is_default
}
const removeAddress = async (address: SavedAddress) => {
  if (!window.confirm(`删除常用地址「${address.label}」？`)) return
  try { await deleteAddress(address.id); await loadAddresses(); if (editingId.value === address.id) resetForm(); message.value = '地址已删除。' }
  catch (error) { console.error(error); message.value = '删除失败。' }
}

onMounted(async () => {
  try {
    await loadAddresses()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.address-item + .address-item {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--line);
}

.address-item p {
  margin: 0.35rem 0;
}
.address-actions { display: flex; gap: .6rem; margin-top: .75rem; }
.default-toggle { display: flex; align-items: center; gap: .5rem; }
</style>
