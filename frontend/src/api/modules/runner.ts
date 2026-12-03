import { apiClient } from '../client'
import type { RunnerOverview, Order } from '../../types'

export const fetchRunnerOverview = async (dormBuilding?: string) => {
  const { data } = await apiClient.get<RunnerOverview>('/runner/overview', {
    params: dormBuilding ? { dorm_building: dormBuilding } : undefined,
  })
  return data
}

export const claimOrder = async (orderId: number, runnerId: number) => {
  const { data } = await apiClient.post<Order>(`/runner/orders/${orderId}/claim`, { runner_id: runnerId })
  return data
}

export const updateRunnerStatus = async (orderId: number, runnerId: number, status: string) => {
  const { data } = await apiClient.patch<Order>(`/runner/orders/${orderId}/status`, { runner_id: runnerId, status })
  return data
}

export const updateRunnerStatusByRunner = async (runnerId: number, status: string) => {
  const { data } = await apiClient.patch<Order>('/runner/status', { runner_id: runnerId, status })
  return data
}
