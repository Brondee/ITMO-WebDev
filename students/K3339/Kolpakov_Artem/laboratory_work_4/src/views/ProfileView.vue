<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, errorMessage } from '@/api/client'
import { session, loadUser, clearSession } from '@/api/auth'
import PageHeading from '@/components/PageHeading.vue'
const router = useRouter()
const email = ref(session.user.email)
const username = reactive({ new_username: '', current_password: '' })
const password = reactive({ current_password: '', new_password: '', re_new_password: '' })
const busy = ref(''),
  error = ref(''),
  success = ref('')
async function save(kind) {
  if (busy.value) return
  error.value = ''
  success.value = ''
  busy.value = kind
  try {
    if (kind === 'email') {
      await api.patch('/auth/users/me/', { email: email.value })
      await loadUser()
    }
    if (kind === 'username') {
      await api.post('/auth/users/set_username/', username)
      await loadUser()
      username.new_username = ''
      username.current_password = ''
    }
    if (kind === 'password') {
      if (password.new_password !== password.re_new_password) {
        error.value = 'Новые пароли не совпадают.'
        return
      }
      await api.post('/auth/users/set_password/', password)
      clearSession()
      router.replace({ path: '/login', query: { expired: '1' } })
      return
    }
    success.value = 'Учётные данные сохранены.'
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    busy.value = ''
  }
}
</script>
<template>
  <PageHeading title="Учётная запись" description="Личные данные и доступ к системе." />
  <v-alert v-if="error" type="error" variant="tonal" role="alert" class="mb-5">{{ error }}</v-alert>
  <v-alert v-if="success" type="success" variant="tonal" class="mb-5">{{ success }}</v-alert>
  <div class="profile-grid">
    <section class="panel">
      <form class="panel-body" @submit.prevent="save('email')">
        <h2>Данные профиля</h2>
        <p class="form-note">
          Логин: <strong>{{ session.user.username }}</strong> ·
          {{ session.user.is_staff ? 'Администратор клуба' : 'Просмотр хроники' }}
        </p>
        <v-text-field
          v-model.trim="email"
          label="E-mail"
          type="email"
          autocomplete="email"
          required
          maxlength="254"
        /><v-btn color="primary" type="submit" :loading="busy === 'email'" :disabled="Boolean(busy)"
          >Сохранить e-mail</v-btn
        >
      </form>
    </section>
    <section class="panel">
      <form class="panel-body" @submit.prevent="save('username')">
        <h2>Изменить логин</h2>
        <v-text-field
          v-model.trim="username.new_username"
          label="Новый логин"
          autocomplete="username"
          required
          maxlength="150"
        /><v-text-field
          v-model="username.current_password"
          label="Текущий пароль"
          type="password"
          autocomplete="current-password"
          required
        /><v-btn
          color="primary"
          type="submit"
          :loading="busy === 'username'"
          :disabled="Boolean(busy)"
          >Изменить логин</v-btn
        >
      </form>
    </section>
    <section class="panel span-two">
      <form class="panel-body" @submit.prevent="save('password')">
        <h2>Безопасность аккаунта</h2>
        <p class="form-note">После смены пароля войдите заново с новым паролем.</p>
        <div class="form-grid">
          <v-text-field
            v-model="password.current_password"
            label="Текущий пароль"
            type="password"
            autocomplete="current-password"
            required
          />
          <div />
          <v-text-field
            v-model="password.new_password"
            label="Новый пароль"
            type="password"
            autocomplete="new-password"
            required
            minlength="8"
          /><v-text-field
            v-model="password.re_new_password"
            label="Повтор нового пароля"
            type="password"
            autocomplete="new-password"
            required
            minlength="8"
          />
        </div>
        <v-btn
          color="primary"
          type="submit"
          :loading="busy === 'password'"
          :disabled="Boolean(busy)"
          >Изменить пароль</v-btn
        >
      </form>
    </section>
  </div>
</template>
