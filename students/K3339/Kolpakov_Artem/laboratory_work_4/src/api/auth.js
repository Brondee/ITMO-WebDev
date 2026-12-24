import { reactive, computed } from 'vue'
import { api, TOKEN_KEY } from './client'

export const session = reactive({ user: null, ready: false })
export const isStaff = computed(() => Boolean(session.user?.is_staff))
let restoring

export function clearSession() {
  sessionStorage.removeItem(TOKEN_KEY)
  session.user = null
  session.ready = true
}

export async function loadUser() {
  const { data } = await api.get('/auth/users/me/')
  session.user = data
  return data
}

export async function restoreSession() {
  if (session.ready) return
  if (!restoring)
    restoring = (async () => {
      try {
        if (sessionStorage.getItem(TOKEN_KEY)) await loadUser()
      } catch {
        clearSession()
      } finally {
        session.ready = true
      }
    })()
  await restoring
}

export async function login(credentials) {
  const { data } = await api.post('/auth/token/login/', credentials)
  sessionStorage.setItem(TOKEN_KEY, data.auth_token)
  try {
    await loadUser()
    session.ready = true
  } catch (error) {
    clearSession()
    throw error
  }
}

export async function logout() {
  // При сетевой ошибке пользователь остаётся в системе и может повторить выход.
  await api.post('/auth/token/logout/')
  clearSession()
}
