import { defineStore } from 'pinia'
import { apiClient } from '../api/client'
import type { Order } from '../types'

export type Role = 'student' | 'runner' | 'admin'

export interface Account {
  id: number
  name: string
  role: Role
  student_id: string
  campus_card_no: string
  phone: string | null
  verified: boolean
}

interface SessionContext {
  user: Account
  orders: Order[]
  reviewed_order_ids: number[]
  complained_order_ids: number[]
}

const tokenKey = 'campus-access-token'
const orderKey = 'campus-current-order-id'

export const useSessionStore = defineStore('session', {
  state: () => ({
    ready: false,
    error: '',
    user: null as Account | null,
    orders: [] as Order[],
    reviewedOrderIds: [] as number[],
    complainedOrderIds: [] as number[],
    activeOrderId: Number(localStorage.getItem(orderKey)) || 0,
  }),
  getters: {
    role: (state): Role | null => state.user?.role ?? null,
    studentId: (state) => state.user?.role === 'student' ? state.user.id : 0,
    runnerId: (state) => state.user?.role === 'runner' ? state.user.id : 0,
    activeOrder: (state) => state.orders.find((order) => order.id === state.activeOrderId) ?? null,
  },
  actions: {
    selectOrder(id: number) {
      this.activeOrderId = id
      if (id) localStorage.setItem(orderKey, String(id))
      else localStorage.removeItem(orderKey)
    },
    async refresh() {
      const { data } = await apiClient.get<SessionContext>('/session/context')
      this.user = data.user
      this.orders = data.orders
      this.reviewedOrderIds = data.reviewed_order_ids
      this.complainedOrderIds = data.complained_order_ids
      if (this.activeOrderId && !data.orders.some((order) => order.id === this.activeOrderId)) {
        this.selectOrder(0)
      }
      this.ready = true
      this.error = ''
    },
    async initialize() {
      if (!localStorage.getItem(tokenKey)) {
        this.ready = true
        this.user = null
        return
      }
      try {
        await this.refresh()
      } catch (error) {
        console.error(error)
        localStorage.removeItem(tokenKey)
        this.user = null
        this.ready = true
      }
    },
    async login(account: string, password: string) {
      const { data } = await apiClient.post<{ access_token: string; user: Account }>('/auth/login', { account, password })
      localStorage.setItem(tokenKey, data.access_token)
      this.user = data.user
      await this.refresh()
    },
    logout() {
      localStorage.removeItem(tokenKey)
      this.user = null
      this.orders = []
      this.reviewedOrderIds = []
      this.complainedOrderIds = []
      this.ready = true
      this.error = ''
    },
  },
})
