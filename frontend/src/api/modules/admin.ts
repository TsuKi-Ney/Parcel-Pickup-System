import { apiClient } from '../client'
import type { AuditLog, DashboardStats, HotspotStat, Order, RuleConfig, UserAdmin } from '../../types'

export const fetchDashboardStats = async () => {
  const { data } = await apiClient.get<DashboardStats>('/admin/dashboard')
  return data
}

export const fetchHotspots = async () => {
  const { data } = await apiClient.get<HotspotStat[]>('/admin/hotspots')
  return data
}

export const fetchAdminOrders = async () => {
  const { data } = await apiClient.get<Order[]>('/admin/orders')
  return data
}

export const fetchAdminUsers = async () => {
  const { data } = await apiClient.get<UserAdmin[]>('/admin/users')
  return data
}

export const updateAdminUser = async (userId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.patch<UserAdmin>(`/admin/users/${userId}`, payload)
  return data
}

export const updateAdminOrder = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.patch<Order>(`/admin/orders/${orderId}`, payload)
  return data
}

export const fetchAuditLogs = async () => {
  const { data } = await apiClient.get<AuditLog[]>('/admin/audit-logs')
  return data
}

export const fetchRules = async () => {
  const { data } = await apiClient.get<RuleConfig[]>('/admin/rules')
  return data
}

export const updateRule = async (key: string, value: string, description?: string) => {
  const { data } = await apiClient.put<RuleConfig>(`/admin/rules/${key}`, { value, description })
  return data
}
