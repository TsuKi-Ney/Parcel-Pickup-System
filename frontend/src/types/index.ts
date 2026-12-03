export interface Order {
  id: number
  order_no: string
  user_id: number
  recipient_name: string
  recipient_phone: string | null
  runner_id: number | null
  pickup_point: string
  dorm_building: string
  dorm_room: string
  pickup_code_masked: string
  note: string | null
  expected_delivery_at: string | null
  status: string
  is_fragile: boolean
  is_large: boolean
  estimated_fee: number
  verification_code_expires_at: string | null
  verified_at: string | null
  claimed_at: string | null
  picked_at: string | null
  delivered_at: string | null
  canceled_at: string | null
  created_at: string
  updated_at: string
}

export interface SavedAddress {
  id: number
  user_id: number
  label: string
  campus_zone: string
  dorm_building: string
  dorm_room: string
  detail: string | null
  is_default: boolean
  created_at: string
  updated_at: string
}

export interface Pricing { base_fee: number; large_fee_extra: number }

export interface RunnerOverview {
  pending_orders: PendingOrderSummary[]
  route_board: RouteBoardItem[]
}

export interface PendingOrderSummary {
  id: number
  order_no: string
  pickup_point: string
  dorm_building: string
  status: string
  expected_delivery_at: string | null
  is_fragile: boolean
  is_large: boolean
}

export interface RouteBoardItem {
  dorm_building: string
  order_count: number
  latest_expected_delivery_at: string | null
}

export interface IdentityVerifyResponse {
  user_id: number
  verified: boolean
  message: string
}

export interface PickupCodeRevealResponse {
  order_id: number
  pickup_code: string
  visible_until: string
}

export interface TempCodeResponse {
  order_id: number
  verification_code: string
  expires_at: string
  message: string
}

export interface AccessLog {
  id: number
  order_id: number
  actor_id: number
  actor_role: string
  visible_until: string
  action: string
  created_at: string
  updated_at: string
}

export interface DelegateReceiver {
  id: number
  order_id: number
  name: string
  relation: string
  phone: string
  is_verified: boolean
  created_at: string
  updated_at: string
}

export interface DeliveryProof {
  id: number
  order_id: number
  proof_type: string
  photo_url: string | null
  recipient_name: string | null
  location_note: string | null
  signed_at: string | null
  sign_status: string
  created_at: string
  updated_at: string
}

export interface Review {
  id: number
  order_id: number
  user_id: number
  runner_id: number
  score_speed: number
  score_attitude: number
  score_integrity: number
  content: string | null
  created_at: string
  updated_at: string
}

export interface Complaint {
  id: number
  order_id: number
  user_id: number
  complaint_type: string
  description: string
  status: string
  handler_note: string | null
  sla_deadline: string | null
  is_overdue: boolean
  order_no: string | null
  student_name: string | null
  created_at: string
  updated_at: string
}

export interface CreditSummary {
  user_id: number
  name: string
  role: string
  credit_score: number
}

export interface CreditProfile {
  credit_score: number
  completed_orders: number
  rating_count: number
  rating_average: number | null
  reviews: Review[]
}

export interface DashboardStats {
  total_orders: number
  pending_orders: number
  delivering_orders: number
  complaint_rate: number
  average_credit_score: number
  overdue_orders: number
  overdue_complaints: number
}

export interface HotspotStat {
  pickup_point: string
  dorm_building: string
  order_count: number
}

export interface UserAdmin {
  id: number
  name: string
  student_id: string
  campus_card_no: string
  role: string
  verified: boolean
  dorm_building: string | null
  dorm_room: string | null
  credit_score: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface RuleConfig {
  id: number
  key: string
  value: string
  description: string | null
  created_at: string
  updated_at: string
}

export interface AuditLog {
  id: number
  actor_id: number | null
  actor_role: string | null
  action: string
  target_type: string
  target_id: number | null
  detail: string | null
  created_at: string
  updated_at: string
}
