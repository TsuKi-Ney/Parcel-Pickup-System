import { apiClient } from '../client'
import type { DelegateReceiver, DeliveryProof } from '../../types'

export const fetchDelegates = async (orderId: number) => {
  const { data } = await apiClient.get<DelegateReceiver[]>(`/delivery/orders/${orderId}/delegates`)
  return data
}

export const confirmDelivery = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<DeliveryProof>(`/delivery/orders/${orderId}/confirm`, payload)
  return data
}

export const confirmDeliveryByRunner = async (runnerId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<DeliveryProof>('/delivery/confirm', { runner_id: runnerId, ...payload })
  return data
}

export const fetchDeliveryProof = async (orderId: number) => {
  const { data } = await apiClient.get<DeliveryProof | null>(`/delivery/orders/${orderId}/proof`)
  return data
}
