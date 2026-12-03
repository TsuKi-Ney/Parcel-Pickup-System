import { defineStore } from 'pinia'
import type { Role } from './session'

export interface NavItem { label: string; to: string }
export interface NavSection { title: string; items: NavItem[] }

export const homeByRole: Record<Role, string> = {
  student: '/user/create-order',
  runner: '/runner/pool',
  admin: '/admin/dashboard',
}

const navigation: Record<Role, NavSection[]> = {
  student: [
    { title: '代取服务', items: [
      { label: '创建订单', to: '/user/create-order' },
      { label: '我的订单', to: '/user/orders' },
      { label: '寝室地址', to: '/user/addresses' },
    ] },
    { title: '安全与反馈', items: [
      { label: '身份资料', to: '/security/verification' },
      { label: '取件确认', to: '/security/pickup-code' },
      { label: '收货确认', to: '/user/receipt' },
      { label: '发表评价', to: '/feedback/reviews' },
      { label: '我的投诉', to: '/feedback/complaints' },
      { label: '评价记录', to: '/feedback/credit' },
    ] },
  ],
  runner: [
    { title: '接单配送', items: [
      { label: '待接订单', to: '/runner/pool' },
      { label: '取件核验', to: '/security/pickup-code' },
      { label: '配送状态', to: '/runner/delivery' },
      { label: '提交送达', to: '/delivery/sign' },
    ] },
    { title: '服务记录', items: [{ label: '我的信用', to: '/feedback/credit' }] },
    { title: '我的账号', items: [{ label: '跑腿员资料', to: '/runner/profile' }] },
  ],
  admin: [
    { title: '运营管理', items: [
      { label: '运营看板', to: '/admin/dashboard' },
      { label: '订单总览', to: '/admin/orders' },
      { label: '用户管理', to: '/admin/users' },
      { label: '投诉处理', to: '/feedback/complaints' },
      { label: '规则配置', to: '/admin/rules' },
    ] },
  ],
}

export const useAppStore = defineStore('app', {
  state: () => ({ brand: '校园代取' }),
  getters: { sections: () => (role: Role | null): NavSection[] => role ? navigation[role] : [] },
})
