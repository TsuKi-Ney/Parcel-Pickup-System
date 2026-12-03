<template>
  <div class="portal-shell">
    <aside class="sidebar">
      <RouterLink class="brand" :to="home" aria-label="校园代取首页">
        <span class="brand-mark" aria-hidden="true">取</span>
        <span><strong>校园代取</strong><small>Campus Delivery</small></span>
      </RouterLink>
      <div class="sidebar-intro">让每件快递，安心到达。</div>
      <nav class="nav-groups" aria-label="主导航">
        <div v-for="(section, index) in sections" :key="section.title" class="nav-section">
          <p><span class="section-index">{{ String(index + 1).padStart(2, '0') }}</span>{{ section.title }}</p>
          <RouterLink v-for="item in section.items" :key="item.to" class="nav-link" :to="item.to">
            <span class="link-dot" aria-hidden="true"></span>{{ item.label }}
          </RouterLink>
        </div>
      </nav>
      <div class="sidebar-foot"><span class="foot-spark">✳</span><span>校园服务工作台<small>取件核验 · 配送留证</small></span></div>
    </aside>
    <div class="main-shell">
      <header class="topbar">
        <div class="topbar-location"><span>校园代取</span><span class="crumb-divider">/</span><strong>{{ currentLabel }}</strong></div>
        <div v-if="session.ready" class="topbar-right">
          <label v-if="session.role !== 'admin' && session.orders.length" class="order-switch">当前订单
            <select aria-label="当前订单" :value="session.activeOrderId" @change="session.selectOrder(Number(($event.target as HTMLSelectElement).value))">
              <option :value="0">选择订单</option>
              <option v-for="order in session.orders" :key="order.id" :value="order.id">{{ order.order_no }} · {{ order.status }}</option>
            </select>
          </label>
          <span class="user-badge">{{ session.user?.name }} · {{ roleLabel }}</span>
          <button class="logout-button" type="button" @click="logout">退出登录</button>
        </div>
      </header>
      <main class="content"><div class="content-inner">
        <div v-if="session.error" class="connection-error" role="alert">{{ session.error }} <button type="button" @click="session.initialize()">重试连接</button></div>
        <RouterView v-else-if="session.ready" />
        <p v-else class="connection-loading">正在连接服务…</p>
      </div></main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { homeByRole, useAppStore } from '../stores/app'
import { useSessionStore } from '../stores/session'
const appStore = useAppStore()
const session = useSessionStore()
const route = useRoute()
const router = useRouter()
const sections = computed(() => appStore.sections(session.role))
const home = computed(() => session.role ? homeByRole[session.role] : '/login')
const roleLabel = computed(() => ({ student: '同学', runner: '跑腿员', admin: '管理员' })[session.role ?? 'student'])
const currentLabel = computed(() => sections.value.flatMap(section => section.items).find(item => item.to === route.path)?.label ?? '工作台')
const logout = async () => { session.logout(); await router.replace('/login') }
</script>

<style scoped>
.portal-shell { display: grid; grid-template-columns: 248px minmax(0, 1fr); min-height: 100dvh; }
.sidebar { position: sticky; top: 0; height: 100dvh; display: flex; flex-direction: column; padding: 1.5rem .9rem 1rem; background: #fff; border-right: 1px solid var(--line); }
.brand { display: flex; align-items: center; gap: .75rem; padding: 0 .6rem; color: var(--text); }
.brand-mark { display: grid; place-items: center; width: 40px; height: 40px; flex: none; border-radius: 12px; background: var(--accent); color: #fff; font-size: 1.1rem; font-weight: 800; box-shadow: 0 7px 15px rgba(216,132,94,.16); }
.brand strong, .brand small { display: block; }
.brand strong { font-size: 1.08rem; letter-spacing: .04em; }
.brand small { margin-top: .12rem; color: #8c9d92; font-size: .64rem; letter-spacing: .045em; }
.sidebar-intro { margin: 1.65rem .65rem 1.2rem; color: #84958a; font-size: .79rem; }
.nav-groups { flex: 1; min-height: 0; overflow-y: auto; padding: 0 .1rem .6rem; scrollbar-width: thin; }
.nav-section { margin-bottom: .8rem; }
.nav-section p { display: flex; align-items: center; gap: .48rem; margin: .65rem .65rem .42rem; color: #94a39a; font-size: .72rem; font-weight: 700; letter-spacing: .055em; }
.section-index { color: #b5c1b8; font-size: .68rem; }
.nav-link { display: flex; align-items: center; gap: .7rem; min-height: 39px; margin: .1rem 0; padding: .56rem .72rem; border-radius: 10px; color: #667176; font-size: .86rem; font-weight: 600; transition: background .16s ease, color .16s ease; }
.nav-link:hover { background: #f7f5f2; color: var(--text); }
.nav-link.router-link-active { background: #f8f0eb; color: #9b573f; font-weight: 750; }
.link-dot { width: 7px; height: 7px; flex: none; border-radius: 50%; background: #ccd1d0; }
.router-link-active .link-dot { background: var(--accent); box-shadow: 0 0 0 4px rgba(216,132,94,.11); }
.sidebar-foot { display: flex; align-items: center; gap: .6rem; margin-top: .45rem; padding: .8rem .75rem; border: 1px solid var(--line); border-radius: 12px; color: #697477; background: #fafaf9; font-size: .76rem; font-weight: 650; }
.sidebar-foot small { display: block; margin-top: .2rem; color: #98a59b; font-size: .69rem; font-weight: 400; }
.foot-spark { color: var(--accent); font-size: 1.25rem; }
.main-shell { min-width: 0; }
.topbar { height: 66px; display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0 clamp(1rem, 2.5vw, 2.2rem); border-bottom: 1px solid var(--line); background: rgba(255,255,255,.86); }
.topbar-location { display: flex; align-items: center; gap: .7rem; color: #8b9b90; font-size: .83rem; white-space: nowrap; }
.topbar-location strong { color: #3c474b; font-weight: 700; }
.crumb-divider { color: #c5d2c8; }
.topbar-right { display: flex; align-items: center; gap: .8rem; min-width: 0; color: #6f787a; font-size: .76rem; white-space: nowrap; }
.order-switch { display: flex; align-items: center; gap: .45rem; }
.order-switch select { max-width: 210px; min-height: 34px; padding: .3rem .55rem; border: 1px solid var(--line); border-radius: 8px; background: #fff; color: var(--text); font-size: .77rem; }
.user-badge { padding: .45rem .7rem; border-radius: 100px; background: #f5f5f2; font-weight: 700; }
.logout-button { padding: .4rem .65rem; border: 1px solid var(--line); border-radius: 8px; background: #fff; color: #657477; font-size: .76rem; cursor: pointer; }
.logout-button:hover { color: #9b573f; border-color: #e7c2b3; }
.content { padding: clamp(1rem, 2.5vw, 2.2rem); }
.content-inner { width: min(100%, 1360px); margin: 0 auto; }
.connection-error, .connection-loading { padding: 1rem; border-radius: 12px; background: #fff3ec; color: #9b573f; }
.connection-error button { margin-left: .6rem; text-decoration: underline; }
@media (max-width: 900px) {
  .portal-shell { display: block; }
  .sidebar { position: relative; height: auto; padding: .9rem 1rem .55rem; }
  .brand { padding: 0; }
  .sidebar-intro, .sidebar-foot, .nav-section p { display: none; }
  .nav-groups { display: flex; gap: .3rem; margin-top: .9rem; overflow-x: auto; overflow-y: hidden; padding: 0 0 .3rem; scrollbar-width: none; }
  .nav-groups::-webkit-scrollbar { display: none; }
  .nav-section { display: flex; flex: none; gap: .3rem; margin: 0; }
  .nav-link { white-space: nowrap; padding: .45rem .7rem; }
  .link-dot { display: none; }
  .topbar { height: 54px; }
}
@media (max-width: 520px) { .topbar-right { gap: .3rem; }.order-switch { display: none; }.user-badge { padding: .35rem .45rem; } }
</style>
