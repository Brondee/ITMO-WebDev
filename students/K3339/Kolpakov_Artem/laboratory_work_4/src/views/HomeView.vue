<script setup>
import { ref, computed, onMounted } from 'vue'
import {
  mdiPlus,
  mdiArrowRight,
  mdiTerrain,
  mdiAccountGroupOutline,
  mdiMapMarkerPath,
  mdiOfficeBuildingOutline,
  mdiFileDocumentOutline,
  mdiChartBoxOutline,
} from '@mdi/js'
import { listAll, errorMessage } from '@/api/client'
import { isStaff } from '@/api/auth'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
import AscentTable from '@/components/AscentTable.vue'
const loading = ref(true)
const error = ref('')
const clubs = ref([]),
  climbers = ref([]),
  mountains = ref([]),
  ascents = ref([])
const recent = computed(() =>
  [...ascents.value]
    .sort(
      (a, b) =>
        new Date(b.actual_start_at || b.planned_start_at) -
        new Date(a.actual_start_at || a.planned_start_at),
    )
    .slice(0, 5),
)
const stats = computed(() => [
  {
    label: 'Восхождения',
    count: ascents.value.length,
    caption: `${ascents.value.filter((a) => a.actual_end_at).length} завершено`,
    icon: mdiMapMarkerPath,
  },
  {
    label: 'Альпинисты',
    count: climbers.value.length,
    caption: 'В истории клуба',
    icon: mdiAccountGroupOutline,
  },
  {
    label: 'Горные вершины',
    count: mountains.value.length,
    caption: 'На карте восхождений',
    icon: mdiTerrain,
  },
  {
    label: 'Клубы',
    count: clubs.value.length,
    caption: 'Объединены высотой',
    icon: mdiOfficeBuildingOutline,
  },
])
async function load() {
  loading.value = true
  error.value = ''
  try {
    ;[clubs.value, climbers.value, mountains.value, ascents.value] = await Promise.all(
      ['clubs', 'climbers', 'mountains', 'ascents'].map((name) => listAll(`/api/${name}/`)),
    )
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
onMounted(load)
</script>
<template>
  <PageHeading
    title="Обзор клуба"
    description="Всё, что объединяет людей, влюблённых в горы."
    eyebrow="ВАША ИСТОРИЯ НАЧИНАЕТСЯ ЗДЕСЬ"
    ><v-btn v-if="isStaff" color="primary" :prepend-icon="mdiPlus" to="/ascents/new"
      >Новое восхождение</v-btn
    ></PageHeading
  >
  <section class="hero">
    <div class="hero-copy">
      <div class="eyebrow">НАВСТРЕЧУ НОВЫМ ВЕРШИНАМ</div>
      <h2>Планируйте маршруты.<br />Сохраняйте историю.</h2>
      <p>От первого шага до покорённой вершины — каждое восхождение под вашим контролем.</p>
      <v-btn color="primary" to="/ascents" :append-icon="mdiArrowRight">К восхождениям</v-btn>
    </div>
    <svg class="hero-art" viewBox="0 0 520 280" aria-hidden="true">
      <circle cx="390" cy="79" r="41" fill="#e2d5a5" />
      <path
        class="contour"
        d="M0 195Q150 20 400 70T550 30M0 215Q150 40 400 90T550 50M0 235Q150 60 400 110T550 70"
      />
      <path d="M20 280 171 70 245 161 331 27 520 280Z" fill="#b2bfa0" />
      <path d="m266 125 65-98 80 111-69-30-31 34Z" fill="#f7f8ee" />
      <path d="m130 128 41-58 52 64-49-23Z" fill="#f7f8ee" />
      <path d="M30 280 210 166 294 244 391 142 530 280Z" fill="#80977b" />
      <path d="m194 280 135-76 147 76Z" fill="#537359" />
      <path d="M0 280 100 212l105 68Z" fill="#6e8b65" />
      <path d="M320 260 327 238l8 22M367 256l10-31 10 31M417 275l9-29 9 29" fill="#345c46" />
      <path d="m82 280 124-47 41 47" fill="#365f49" />
    </svg>
  </section>
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <div v-if="!error" class="stat-grid">
    <div v-for="stat in stats" :key="stat.label" class="stat-card">
      <div class="stat-label">
        {{ stat.label }}<v-icon :icon="stat.icon" size="19" color="primary" />
      </div>
      <div class="stat-number">{{ loading ? '—' : stat.count }}</div>
      <div class="stat-caption">{{ stat.caption }}</div>
    </div>
  </div>
  <div class="home-grid">
    <section class="panel">
      <div class="panel-heading">
        <div>
          <h2>Хроника восхождений</h2>
          <p class="subtle mt-1">Последние планы и события клуба</p>
        </div>
        <v-btn variant="text" size="small" to="/ascents" :append-icon="mdiArrowRight"
          >Все группы</v-btn
        >
      </div>
      <AscentTable v-if="recent.length" :ascents="recent" /><FeedbackState
        v-else
        :loading="loading"
        :empty="!error"
        text="Восхождения ещё не добавлены"
      />
    </section>
    <section class="panel">
      <div class="panel-heading"><h2>Быстрый доступ</h2></div>
      <RouterLink to="/reports" class="quick-link"
        ><v-icon :icon="mdiFileDocumentOutline" color="primary" /><span
          >Отчёт за период<small>Группы и участники по вершинам</small></span
        ><v-icon :icon="mdiArrowRight" size="17" /></RouterLink
      ><RouterLink to="/analytics" class="quick-link"
        ><v-icon :icon="mdiChartBoxOutline" color="primary" /><span
          >Аналитика клуба<small>Пять запросов к хронике</small></span
        ><v-icon :icon="mdiArrowRight" size="17" /></RouterLink
      ><RouterLink to="/mountains" class="quick-link"
        ><v-icon :icon="mdiTerrain" color="primary" /><span
          >Горные вершины<small>Откройте новые направления</small></span
        ><v-icon :icon="mdiArrowRight" size="17" /></RouterLink
      ><RouterLink to="/climbers" class="quick-link"
        ><v-icon :icon="mdiAccountGroupOutline" color="primary" /><span
          >Наши альпинисты<small>Люди и история их восхождений</small></span
        ><v-icon :icon="mdiArrowRight" size="17"
      /></RouterLink>
    </section>
  </div>
</template>
