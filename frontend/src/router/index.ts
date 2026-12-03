import { createRouter, createWebHistory } from 'vue-router'
import type { Role } from '../stores/session'
import { useSessionStore } from '../stores/session'
import { homeByRole } from '../stores/app'

import PortalLayout from '../layouts/PortalLayout.vue'
import LoginView from '../views/LoginView.vue'
import OrderCreateView from '../views/user/OrderCreateView.vue'
import OrderListView from '../views/user/OrderListView.vue'
import AddressesView from '../views/user/AddressesView.vue'
import ReceiptView from '../views/user/ReceiptView.vue'
import VerificationView from '../views/security/VerificationView.vue'
import PickupCodeView from '../views/security/PickupCodeView.vue'
import OrderPoolView from '../views/runner/OrderPoolView.vue'
import RunnerProfileView from '../views/runner/RunnerProfileView.vue'
import DeliveryView from '../views/runner/DeliveryView.vue'
import SignView from '../views/delivery/SignView.vue'
import ReviewView from '../views/feedback/ReviewView.vue'
import ComplaintView from '../views/feedback/ComplaintView.vue'
import CreditView from '../views/feedback/CreditView.vue'
import DashboardView from '../views/admin/DashboardView.vue'
import OrderAdminView from '../views/admin/OrderAdminView.vue'
import UserAdminView from '../views/admin/UserAdminView.vue'
import RuleAdminView from '../views/admin/RuleAdminView.vue'

const student: Role[] = ['student']
const runner: Role[] = ['runner']
const admin: Role[] = ['admin']
const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: LoginView },
    { path: '/', component: PortalLayout, children: [
      { path: '', component: OrderCreateView },
      { path: 'user/create-order', component: OrderCreateView, meta: { roles: student } },
      { path: 'user/orders', component: OrderListView, meta: { roles: student } },
      { path: 'user/addresses', component: AddressesView, meta: { roles: student } },
      { path: 'user/receipt', component: ReceiptView, meta: { roles: student } },
      { path: 'security/verification', component: VerificationView, meta: { roles: student } },
      { path: 'security/pickup-code', component: PickupCodeView, meta: { roles: [...student, ...runner] } },
      { path: 'runner/pool', component: OrderPoolView, meta: { roles: runner } },
      { path: 'runner/profile', component: RunnerProfileView, meta: { roles: runner } },
      { path: 'runner/delivery', component: DeliveryView, meta: { roles: runner } },
      { path: 'delivery/sign', component: SignView, meta: { roles: runner } },
      { path: 'feedback/reviews', component: ReviewView, meta: { roles: student } },
      { path: 'feedback/complaints', component: ComplaintView, meta: { roles: [...student, ...admin] } },
      { path: 'feedback/credit', component: CreditView, meta: { roles: [...student, ...runner] } },
      { path: 'admin/dashboard', component: DashboardView, meta: { roles: admin } },
      { path: 'admin/orders', component: OrderAdminView, meta: { roles: admin } },
      { path: 'admin/users', component: UserAdminView, meta: { roles: admin } },
      { path: 'admin/rules', component: RuleAdminView, meta: { roles: admin } },
    ] },
  ],
})

router.beforeEach(async (to) => {
  const session = useSessionStore()
  if (!session.ready) await session.initialize()
  if (to.path === '/login') return session.role ? homeByRole[session.role] : true
  if (!session.role) return '/login'
  if (to.path === '/') return homeByRole[session.role]
  const roles = to.meta.roles as Role[] | undefined
  if (roles && !roles.includes(session.role)) return homeByRole[session.role]
  return true
})

export default router
