<script setup>
import { ref, computed, watch } from 'vue'
import { listAll, errorMessage } from '@/api/client'
import { validPeriod } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
import PeriodFilter from '@/components/PeriodFilter.vue'
import AscentTable from '@/components/AscentTable.vue'
const queries = [
  {
    value: 'climbers',
    title: '1. Альпинисты за период',
    path: '/api/climbers/',
    period: true,
    description: 'Участники состоявшихся восхождений, пересекающих выбранный период.',
    columns: [
      { key: 'full_name', label: 'Альпинист' },
      { key: 'address', label: 'Адрес' },
      { key: 'club_name', label: 'Клуб' },
    ],
  },
  {
    value: 'ascents',
    title: '2. Восхождения за период',
    path: '/api/ascents/',
    period: true,
    description: 'Группы, находившиеся на маршруте в выбранный период, включая ещё не вернувшиеся.',
  },
  {
    value: 'mountain-climbers',
    title: '3. Альпинисты на каждой горе',
    path: '/api/statistics/mountain-climbers/',
    description:
      'Число разных альпинистов на каждой горе. Повторные посещения одним человеком не увеличивают число.',
    columns: [
      { key: 'name', label: 'Вершина' },
      { key: 'elevation_m', label: 'Высота, м' },
      { key: 'country', label: 'Страна' },
      { key: 'climbers_count', label: 'Альпинистов' },
    ],
  },
  {
    value: 'without-ascents',
    title: '4. Вершины без восхождений',
    path: '/api/statistics/mountains-without-ascents/',
    description: 'Вершины, на которые ещё не было состоявшихся восхождений. Планы не считаются.',
    columns: [
      { key: 'name', label: 'Вершина' },
      { key: 'elevation_m', label: 'Высота, м' },
      { key: 'country', label: 'Страна' },
      { key: 'region', label: 'Район' },
    ],
  },
  {
    value: 'climber-ascents',
    title: '5. Восхождения альпинистов по вершинам',
    path: '/api/statistics/climber-ascents/',
    description: 'Количество состоявшихся восхождений для каждой пары «альпинист — вершина».',
    columns: [
      { key: 'climber_name', label: 'Альпинист' },
      { key: 'mountain_name', label: 'Вершина' },
      { key: 'ascents_count', label: 'Восхождений' },
    ],
  },
]
const query = ref('climbers'),
  period = ref({ date_from: '2026-07-01', date_to: '2026-07-31' })
const current = computed(() => queries.find((q) => q.value === query.value))
const rows = ref([]),
  loading = ref(false),
  error = ref(''),
  ran = ref(false),
  executedPeriod = ref(null)
watch(query, () => {
  rows.value = []
  ran.value = false
  error.value = ''
})
async function run() {
  if (
    loading.value ||
    (current.value.period && !validPeriod(period.value.date_from, period.value.date_to))
  )
    return
  loading.value = true
  error.value = ''
  ran.value = false
  try {
    const params = current.value.period ? { ...period.value } : {}
    rows.value = await listAll(current.value.path, params)
    executedPeriod.value = current.value.period ? params : null
    ran.value = true
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
</script>
<template>
  <PageHeading
    title="Аналитические запросы"
    description="Пять способов посмотреть на историю клуба в цифрах и фактах."
    eyebrow="ЗА КАЖДОЙ ЦИФРОЙ — ВОСХОЖДЕНИЕ"
  />
  <section class="panel">
    <div class="panel-body">
      <v-select
        v-model="query"
        label="Запрос"
        :items="queries"
        item-title="title"
        item-value="value"
        :disabled="loading"
        class="analytics-picker"
      />
      <p class="form-note">{{ current.description }}</p>
      <PeriodFilter
        v-if="current.period"
        v-model="period"
        :loading="loading"
        label="Выполнить запрос"
        @submit="run"
      /><v-btn v-else color="primary" :loading="loading" @click="run">Выполнить запрос</v-btn>
    </div>
  </section>
  <div class="section-gap">
    <FeedbackState
      :loading="loading"
      :error="error"
      :empty="ran && !rows.length"
      text="По запросу нет данных"
      @retry="run"
    />
    <section v-if="ran && rows.length" class="panel">
      <div class="panel-heading">
        <div>
          <h2>Результат запроса</h2>
          <p v-if="executedPeriod" class="subtle mt-1">
            {{ executedPeriod.date_from }} — {{ executedPeriod.date_to }}, обе даты включены
          </p>
        </div>
        <span class="subtle">Записей: {{ rows.length }}</span>
      </div>
      <AscentTable v-if="query === 'ascents'" :ascents="rows" />
      <div v-else class="table-scroll">
        <v-table class="data-table"
          ><thead>
            <tr>
              <th v-for="col in current.columns" :key="col.key">{{ col.label }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, index) in rows" :key="row.id || index">
              <td v-for="col in current.columns" :key="col.key">
                {{ row[col.key] ?? 'Без клуба' }}
              </td>
            </tr>
          </tbody></v-table
        >
      </div>
    </section>
    <p v-if="!ran && !loading && !error" class="notice">
      Выберите запрос и нажмите «Выполнить запрос».
    </p>
  </div>
</template>
