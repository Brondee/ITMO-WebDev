<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  mdiTerrain,
  mdiViewDashboardOutline,
  mdiAccountGroupOutline,
  mdiOfficeBuildingOutline,
  mdiMapMarkerPath,
  mdiChartBoxOutline,
  mdiFileDocumentOutline,
  mdiAccountCircleOutline,
  mdiLogout,
  mdiMenu,
  mdiArrowTopRight,
  mdiCodeBraces,
} from '@mdi/js'
import { session, logout } from '@/api/auth'
import { errorMessage } from '@/api/client'

const route = useRoute()
const router = useRouter()
const mobileOpen = ref(false)
const leaving = ref(false)
const error = ref('')
const navigation = [
  { to: '/', text: 'Обзор клуба', icon: mdiViewDashboardOutline },
  { to: '/ascents', text: 'Восхождения', icon: mdiMapMarkerPath },
  { to: '/climbers', text: 'Альпинисты', icon: mdiAccountGroupOutline },
  { to: '/mountains', text: 'Горные вершины', icon: mdiTerrain },
  { to: '/clubs', text: 'Клубы', icon: mdiOfficeBuildingOutline },
  { to: '/analytics', text: 'Аналитика', icon: mdiChartBoxOutline },
  { to: '/reports', text: 'Отчёты', icon: mdiFileDocumentOutline },
]
async function signOut() {
  leaving.value = true
  try {
    await logout()
    mobileOpen.value = false
    router.push('/login')
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    leaving.value = false
  }
}
</script>

<template>
  <v-app>
    <div v-if="session.user" class="app-layout">
      <button
        v-if="mobileOpen"
        class="nav-backdrop"
        aria-label="Закрыть меню"
        @click="mobileOpen = false"
      />
      <aside class="sidebar" :class="{ 'is-open': mobileOpen }">
        <RouterLink to="/" class="brand" @click="mobileOpen = false">
          <span class="brand-mark"><v-icon :icon="mdiTerrain" size="29" /></span>
          <span>ВЫСОТА<small>АЛЬПИНИСТСКИЙ КЛУБ</small></span>
        </RouterLink>
        <div class="sidebar-label">РАБОЧЕЕ ПРОСТРАНСТВО</div>
        <nav aria-label="Основные разделы">
          <RouterLink
            v-for="item in navigation"
            :key="item.to"
            :to="item.to"
            class="nav-item"
            :class="{
              active: item.to === '/' ? route.path === '/' : route.path.startsWith(item.to),
            }"
            @click="mobileOpen = false"
          >
            <v-icon :icon="item.icon" size="20" /><span>{{ item.text }}</span>
          </RouterLink>
        </nav>
        <div class="sidebar-note">
          <span class="small-caps">ВЫШЕ ТОЛЬКО НЕБО</span>
          <p>Каждое восхождение<br />становится историей.</p>
          <v-icon :icon="mdiArrowTopRight" size="20" />
        </div>
        <div class="sidebar-bottom">
          <RouterLink to="/warriors" class="nav-item" @click="mobileOpen = false"
            ><v-icon :icon="mdiCodeBraces" size="20" />Практика 4.2</RouterLink
          >
          <RouterLink to="/profile" class="profile-link" @click="mobileOpen = false">
            <span class="avatar">{{ session.user.username.slice(0, 1).toUpperCase() }}</span>
            <span class="profile-copy"
              ><strong>{{ session.user.username }}</strong
              ><small>{{
                session.user.is_staff ? 'Администратор клуба' : 'Участник клуба'
              }}</small></span
            >
            <v-icon :icon="mdiAccountCircleOutline" size="20" />
          </RouterLink>
          <v-btn
            class="logout-button"
            variant="text"
            :prepend-icon="mdiLogout"
            :loading="leaving"
            @click="signOut"
            >Выйти из системы</v-btn
          >
        </div>
      </aside>
      <div class="workspace">
        <header class="topbar">
          <div class="topbar-left">
            <v-btn
              class="mobile-menu"
              variant="text"
              :icon="mdiMenu"
              aria-label="Открыть меню"
              @click="mobileOpen = !mobileOpen"
            /><span class="breadcrumb"
              >Клуб <span>/</span> <strong>{{ route.meta.title }}</strong></span
            >
          </div>
          <span class="topbar-badge"><i />Хроника восхождений</span>
        </header>
        <v-main
          ><div class="page-content"><RouterView :key="route.path" /></div
        ></v-main>
        <footer class="footer">
          <span>ВЫСОТА · Хроника альпинистского клуба</span
          ><span>Время в интерфейсе: Москва (UTC+3)</span>
        </footer>
      </div>
    </div>
    <v-main v-else><RouterView :key="route.path" /></v-main>
    <v-snackbar
      :model-value="Boolean(error)"
      color="error"
      timeout="8000"
      @update:model-value="error = ''"
      >{{ error
      }}<template #actions
        ><v-btn variant="text" @click="error = ''">Закрыть</v-btn></template
      ></v-snackbar
    >
  </v-app>
</template>
