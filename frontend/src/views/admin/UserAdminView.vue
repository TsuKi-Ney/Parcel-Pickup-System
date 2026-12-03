<template>
  <div class="page-shell">
    <PageHero
      eyebrow="人员管理"
      title="用户管理"
      description="查看账号状态、角色与信用分，处理人员信息。"
    />

    <PanelCard title="账号列表">
      <table class="data-table">
        <thead>
          <tr>
            <th>姓名</th>
            <th>学号</th>
            <th>角色</th>
            <th>认证状态</th>
            <th>信用分</th>
            <th>账号状态</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.name }}</td>
            <td>{{ user.student_id }}</td>
            <td>{{ user.role }}</td>
            <td>{{ user.verified ? '已认证' : '未认证' }}</td>
            <td>{{ user.credit_score }}</td>
            <td>{{ user.is_active ? '启用中' : '已停用' }}</td>
            <td class="action-cell">
              <button class="button-secondary" type="button" @click="toggleVerify(user)">
                {{ user.verified ? '取消认证' : '通过认证' }}
              </button>
              <button v-if="user.role !== 'admin'" class="button-secondary" type="button" @click="toggleActive(user)">
                {{ user.is_active ? '停用账号' : '恢复账号' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </PanelCard>
    <p v-if="message" role="status">{{ message }}</p>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { fetchAdminUsers, updateAdminUser } from '../../api/modules/admin'
import PageHero from '../../components/common/PageHero.vue'
import PanelCard from '../../components/common/PanelCard.vue'
import type { UserAdmin } from '../../types'

const users = ref<UserAdmin[]>([])
const message = ref('')

const loadUsers = async () => {
  users.value = await fetchAdminUsers()
}

const toggleVerify = async (user: UserAdmin) => {
  try {
    await updateAdminUser(user.id, { verified: !user.verified })
    await loadUsers()
    message.value = `已更新 ${user.name} 的认证状态。`
  } catch (error) {
    console.error(error)
    message.value = '更新认证状态失败。'
  }
}

const toggleActive = async (user: UserAdmin) => {
  try {
    await updateAdminUser(user.id, { is_active: !user.is_active })
    await loadUsers()
    message.value = `已更新 ${user.name} 的账号状态。`
  } catch (error) {
    console.error(error)
    message.value = '更新账号状态失败。'
  }
}

onMounted(async () => {
  try {
    await loadUsers()
  } catch (error) {
    console.error(error)
  }
})
</script>

<style scoped>
.action-cell {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}
</style>
