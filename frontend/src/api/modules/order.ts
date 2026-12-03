import { apiClient } from '../client'
import type { DelegateReceiver, DeliveryProof, Order, Pricing, SavedAddress } from '../../types'

export const fetchOrders = async (userId?: number) => {
  const { data } = await apiClient.get<Order[]>('/orders', {
    params: userId ? { user_id: userId } : undefined,
  })
  return data
}

export const fetchPricing = async () => {
  const { data } = await apiClient.get<Pricing>('/orders/pricing')
  return data
}

export const createOrder = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<Order>('/orders', payload)
  return data
}

export const updateOrder = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.patch<Order>(`/orders/${orderId}`, payload)
  return data
}

export const cancelOrder = async (orderId: number) => {
  const { data } = await apiClient.post<Order>(`/orders/${orderId}/cancel`)
  return data
}

export const fetchMyDeliveryProof = async (orderId: number) => {
  const { data } = await apiClient.get<DeliveryProof | null>(`/orders/${orderId}/proof`)
  return data
}

export const confirmReceipt = async (orderId: number) => {
  const { data } = await apiClient.post<Order>(`/orders/${orderId}/confirm-receipt`)
  return data
}

export const fetchMyDelegates = async (orderId: number) => {
  const { data } = await apiClient.get<DelegateReceiver[]>(`/orders/${orderId}/delegates`)
  return data
}

export const authorizeDelegate = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<DelegateReceiver>(`/orders/${orderId}/delegates`, { ...payload, order_id: orderId })
  return data
}

export const fetchAddresses = async (userId: number) => {
  const { data } = await apiClient.get<SavedAddress[]>('/orders/addresses', { params: { user_id: userId } })
  return data
}

export const createAddress = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<SavedAddress>('/orders/addresses', payload)
  return data
}

export const updateAddress = async (addressId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.put<SavedAddress>(`/orders/addresses/${addressId}`, payload)
  return data
}

export const deleteAddress = async (addressId: number) => {
  await apiClient.delete(`/orders/addresses/${addressId}`)
}
