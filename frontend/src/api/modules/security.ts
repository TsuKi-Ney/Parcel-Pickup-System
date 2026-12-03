import { apiClient } from '../client'
import type {
  AccessLog,
  IdentityVerifyResponse,
  PickupCodeRevealResponse,
  TempCodeResponse,
} from '../../types'

export const verifyIdentity = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<IdentityVerifyResponse>('/security/verify', payload)
  return data
}

export const submitRunnerProfile = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<IdentityVerifyResponse>('/security/runner/profile', payload)
  return data
}

export const revealPickupCode = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<PickupCodeRevealResponse>(`/security/orders/${orderId}/reveal-code`, payload)
  return data
}

export const issueTempCode = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<TempCodeResponse>(`/security/orders/${orderId}/issue-temp-code`, payload)
  return data
}

export const confirmTempCode = async (orderId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.post(`/security/orders/${orderId}/confirm-temp-code`, payload)
  return data
}

export const fetchAccessLogs = async (
  orderId: number,
  actorId: number,
  actorRole: string,
  filters?: Record<string, unknown>,
) => {
  const { data } = await apiClient.get<AccessLog[]>(`/security/orders/${orderId}/access-logs`, {
    params: {
      actor_id: actorId,
      actor_role: actorRole,
      ...filters,
    },
  })
  return data
}
