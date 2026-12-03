<template>
  <main class="login-page">
    <div class="login-wrap">
      <section class="login-intro">
        <div class="login-brand"><span class="brand-mark">取</span><span>校园代取</span></div>
        <p class="eyebrow">CAMPUS DELIVERY</p>
        <h1>让每件快递，<br />安心到达。</h1>
        <p class="intro-copy">从下单、接单到送达，每一步都清楚可查。</p>
        <div class="journey"><span>01 发布需求</span><span>02 安全取件</span><span>03 送达签收</span></div>
      </section>
      <section class="login-card">
        <p class="card-kicker">欢迎回来</p>
        <h2>登录工作台</h2>
        <p class="card-copy">使用你的账号进入对应的服务页面。</p>
        <form @submit.prevent="submit">
          <label for="account">账号</label>
          <input id="account" v-model.trim="account" autocomplete="username" placeholder="请输入学号或工作账号" required />
          <label for="password">密码</label>
          <input id="password" v-model="password" type="password" autocomplete="current-password" placeholder="请输入密码" required />
          <p v-if="error" class="login-error" role="alert">{{ error }}</p>
          <button type="submit" :disabled="busy">{{ busy ? '正在登录…' : '登录' }}<span aria-hidden="true">→</span></button>
        </form>
      </section>
    </div>
  </main>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSessionStore } from '../stores/session'
import { homeByRole } from '../stores/app'

const router = useRouter()
const session = useSessionStore()
const account = ref('')
const password = ref('')
const busy = ref(false)
const error = ref('')
const submit = async () => {
  busy.value = true
  error.value = ''
  try {
    await session.login(account.value, password.value)
    if (session.role) await router.replace(homeByRole[session.role])
  } catch (cause) {
    console.error(cause)
    error.value = '账号或密码不正确，请核对后重试。'
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.login-page { min-height: 100dvh; display: grid; place-items: center; padding: 2rem; background: #f7f7f4; }
.login-wrap { display: grid; grid-template-columns: minmax(0, 1.08fr) minmax(340px, .92fr); width: min(100%, 1050px); min-height: 590px; border: 1px solid #e7e8e3; border-radius: 30px; overflow: hidden; background: white; box-shadow: 0 20px 70px #243c4110; }
.login-intro { display: flex; flex-direction: column; padding: clamp(2rem, 5vw, 4rem); background: #f3f1ec; }
.login-brand { display: flex; align-items: center; gap: .7rem; font-weight: 800; font-size: 1.15rem; }
.brand-mark { display: grid; place-items: center; width: 38px; height: 38px; border-radius: 10px; background: #d8845e; color: white; }
.eyebrow { margin: auto 0 .7rem; color: #ba7656; font-size: .72rem; font-weight: 800; letter-spacing: .16em; }
h1 { margin: 0; color: #242e30; font-size: clamp(2.5rem, 4.1vw, 4.2rem); line-height: 1.22; letter-spacing: -.04em; }
.intro-copy { margin: 1.2rem 0 2.2rem; color: #758184; font-size: .98rem; }
.journey { display: flex; flex-wrap: wrap; gap: .55rem; }
.journey span { padding: .55rem .7rem; border: 1px solid #dfded7; border-radius: 99px; color: #657476; font-size: .76rem; }
.login-card { display: flex; flex-direction: column; justify-content: center; padding: clamp(2rem, 5vw, 4.5rem); }
.card-kicker { margin: 0 0 .45rem; color: #bc7552; font-size: .8rem; font-weight: 800; }
h2 { margin: 0; font-size: 2rem; color: #253136; }
.card-copy { margin: .6rem 0 2rem; color: #819093; font-size: .9rem; }
form { display: grid; }
label { margin-bottom: .55rem; color: #3b4a50; font-size: .85rem; font-weight: 700; }
input { height: 50px; padding: 0 .9rem; margin-bottom: 1.2rem; border: 1px solid #e0e4e2; border-radius: 11px; background: #fff; font-size: .95rem; }
input:focus { outline: 2px solid #d8845e70; border-color: #d8845e; }
button { display: flex; justify-content: space-between; align-items: center; height: 52px; padding: 0 1.15rem; margin-top: .5rem; border: 0; border-radius: 11px; background: #304c5b; color: #fff; font-weight: 750; cursor: pointer; }
button:disabled { opacity: .65; cursor: wait; }
.login-error { margin: 0 0 .5rem; color: #b64f3b; font-size: .8rem; }
@media (max-width: 760px) { .login-page { padding: 1rem; }.login-wrap { display: block; min-height: 0; }.login-intro { min-height: 230px; }.eyebrow { margin-top: 2rem; }.journey { display: none; }.login-card { padding: 2rem; } }
</style>
