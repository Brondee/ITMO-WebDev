<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { mdiTerrain, mdiArrowRight } from '@mdi/js'
import { api, errorMessage } from '@/api/client'
import { login } from '@/api/auth'
const route = useRoute()
const router = useRouter()
const registration = computed(() => route.path === '/register')
const form = ref({ username: '', email: '', password: '', re_password: '' })
const saving = ref(false)
const error = ref('')
const registered = ref(false)
async function submit() {
  if (saving.value) return
  error.value = ''
  if (registration.value && form.value.password !== form.value.re_password) {
    error.value = 'Пароли не совпадают.'
    return
  }
  saving.value = true
  try {
    if (registration.value && !registered.value) {
      await api.post('/auth/users/', form.value)
      registered.value = true
    }
    await login({ username: form.value.username, password: form.value.password })
    const next = route.query.next
    router.replace(
      typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') ? next : '/',
    )
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    saving.value = false
  }
}
</script>
<template>
  <div class="auth-page">
    <aside class="auth-story">
      <RouterLink class="brand" to="/login"
        ><span class="brand-mark"><v-icon :icon="mdiTerrain" size="34" /></span
        ><span>ВЫСОТА<small>АЛЬПИНИСТСКИЙ КЛУБ</small></span></RouterLink
      >
      <div class="auth-story-content">
        <div class="eyebrow">У КАЖДОЙ ВЕРШИНЫ СВОЯ ИСТОРИЯ</div>
        <h1>Большие высоты.<br />Общая история.</h1>
        <p>Люди, маршруты и восхождения в одном пространстве вашего клуба.</p>
      </div>
      <svg class="auth-mountain" viewBox="0 0 640 400" aria-hidden="true">
        <path d="M0 400 190 100 270 200 390 20 640 400Z" fill="#d5e0bb" />
        <path d="m300 156 90-136 100 152-99-47-37 57Z" fill="#fff" />
        <path d="m120 208 70-108 80 100-77-39Z" fill="#fff" />
        <path d="M0 400 225 214 330 400 425 230 640 400" fill="#57856b" />
      </svg>
      <div class="auth-story-footer">ХРОНИКА ВОСХОЖДЕНИЙ · ВАРИАНТ 15</div>
    </aside>
    <div class="auth-form-wrap">
      <form class="auth-form" @submit.prevent="submit">
        <div class="eyebrow">ДОБРО ПОЖАЛОВАТЬ В КЛУБ</div>
        <h1>{{ registration ? 'Создать аккаунт' : 'Вход в систему' }}</h1>
        <p>
          {{
            registration
              ? 'Зарегистрируйтесь, чтобы просматривать хронику клуба.'
              : 'Войдите, чтобы продолжить работу с хроникой.'
          }}
        </p>
        <v-alert v-if="route.query.expired" variant="tonal" type="info" class="mb-5"
          >Сессия истекла. Войдите ещё раз.</v-alert
        >
        <v-alert v-if="error" variant="tonal" type="error" role="alert" class="mb-5">{{
          error
        }}</v-alert>
        <v-alert v-if="registered" variant="tonal" type="success" class="mb-5"
          >Аккаунт создан. Если вход не выполнился, повторите его.</v-alert
        >
        <v-text-field
          v-model.trim="form.username"
          label="Логин"
          autocomplete="username"
          required
          maxlength="150"
        />
        <v-text-field
          v-if="registration"
          v-model.trim="form.email"
          label="E-mail"
          type="email"
          autocomplete="email"
          required
          maxlength="254"
        />
        <v-text-field
          v-model="form.password"
          label="Пароль"
          type="password"
          :autocomplete="registration ? 'new-password' : 'current-password'"
          required
          :minlength="registration ? 8 : undefined"
          :hint="
            registration ? 'От 8 символов. Не используйте распространённые пароли.' : undefined
          "
          :persistent-hint="registration"
        />
        <v-text-field
          v-if="registration"
          v-model="form.re_password"
          label="Повтор пароля"
          type="password"
          autocomplete="new-password"
          required
          minlength="8"
          class="mt-3"
        />
        <v-btn
          block
          color="primary"
          height="49"
          type="submit"
          :loading="saving"
          :append-icon="mdiArrowRight"
          >{{ registration ? 'Зарегистрироваться' : 'Войти' }}</v-btn
        >
        <p class="auth-switch">
          {{ registration ? 'Уже есть аккаунт?' : 'Ещё нет аккаунта?' }}
          <RouterLink :to="registration ? '/login' : '/register'">{{
            registration ? 'Войти' : 'Зарегистрироваться'
          }}</RouterLink>
        </p>
      </form>
    </div>
  </div>
</template>
