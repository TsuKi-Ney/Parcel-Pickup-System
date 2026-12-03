import { apiClient } from '../client'
import type { Complaint, CreditProfile, Review } from '../../types'

export const fetchReviews = async () => {
  const { data } = await apiClient.get<Review[]>('/feedback/reviews')
  return data
}

export const createReview = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<Review>('/feedback/reviews', payload)
  return data
}

export const fetchComplaints = async () => {
  const { data } = await apiClient.get<Complaint[]>('/feedback/complaints')
  return data
}

export const createComplaint = async (payload: Record<string, unknown>) => {
  const { data } = await apiClient.post<Complaint>('/feedback/complaints', payload)
  return data
}

export const updateComplaint = async (complaintId: number, payload: Record<string, unknown>) => {
  const { data } = await apiClient.patch<Complaint>(`/feedback/complaints/${complaintId}`, payload)
  return data
}

export const fetchMyCredit = async () => {
  const { data } = await apiClient.get<CreditProfile>('/feedback/credit/me')
  return data
}
