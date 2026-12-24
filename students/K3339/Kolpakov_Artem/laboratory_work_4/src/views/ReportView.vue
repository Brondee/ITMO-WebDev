<script setup>
import { ref } from 'vue'
import { mdiPrinterOutline } from '@mdi/js'
import { api, errorMessage } from '@/api/client'
import { validPeriod, formatDate, outcome } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
import PeriodFilter from '@/components/PeriodFilter.vue'
const period = ref({ date_from: '2026-07-01', date_to: '2026-07-31' })
const report = ref(null),
  loading = ref(false),
  error = ref('')
async function run() {
  if (loading.value || !validPeriod(period.value.date_from, period.value.date_to)) return
  loading.value = true
  error.value = ''
  report.value = null
  try {
    report.value = (await api.get('/api/reports/ascents/', { params: { ...period.value } })).data
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
function printReport() {
  window.print()
}
</script>
<template>
  <PageHeading
    title="Отчёт по восхождениям"
    description="Хронология по каждой вершине с количеством участников и общим итогом."
    eyebrow="ИСТОРИЯ, КОТОРАЯ ОСТАЁТСЯ"
    ><v-btn v-if="report" variant="outlined" :prepend-icon="mdiPrinterOutline" @click="printReport"
      >Печать / PDF</v-btn
    ></PageHeading
  >
  <section class="panel no-print">
    <div class="panel-body">
      <PeriodFilter v-model="period" :loading="loading" label="Сформировать отчёт" @submit="run" />
      <p class="subtle mt-4">
        Обе даты включены. Отчёт учитывает фактическое нахождение группы на маршруте в выбранный
        период.
      </p>
    </div>
  </section>
  <FeedbackState class="section-gap" :loading="loading" :error="error" @retry="run" />
  <template v-if="report"
    ><p class="subtle">
      Период отчёта: {{ report.date_from }} — {{ report.date_to }} · Москва (UTC+3)
    </p>
    <div class="report-summary">
      <div>
        <strong>{{ report.total_groups }}</strong><span>Групп в отчёте</span>
      </div>
      <div>
        <strong>{{ report.total_participants }}</strong><span>Всего участий в группах</span>
      </div>
      <div>
        <strong>{{ report.unique_climbers }}</strong><span>Уникальных альпинистов</span>
      </div>
    </div>
    <section
      v-for="entry in report.mountains"
      :key="entry.mountain.id"
      class="panel report-mountain"
    >
      <div class="panel-heading">
        <div>
          <h2>
            {{ entry.mountain.name }} <span class="subtle">{{ entry.mountain.elevation_m }} м</span>
          </h2>
          <p class="subtle mt-1">{{ entry.mountain.country }} · {{ entry.mountain.region }}</p>
        </div>
        <span class="subtle"
          >Групп: {{ entry.groups.length }} · Участий:
          {{ entry.groups.reduce((sum, group) => sum + group.participants_count, 0) }}</span
        >
      </div>
      <div v-if="entry.groups.length" class="table-scroll">
        <v-table class="data-table"
          ><thead>
            <tr>
              <th>Группа</th>
              <th>Маршрут</th>
              <th>Фактическое начало</th>
              <th>Фактическое окончание</th>
              <th>Участники</th>
              <th>Результат</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="group in entry.groups" :key="group.id">
              <td>
                <RouterLink :to="`/ascents/${group.id}`" class="table-link"
                  >№{{ group.id }}</RouterLink
                >
              </td>
              <td>{{ group.route_description }}</td>
              <td>{{ formatDate(group.actual_start_at) }}</td>
              <td>{{ formatDate(group.actual_end_at) }}</td>
              <td>{{ group.participants_count }}</td>
              <td>{{ outcome(group.group_success) }}</td>
            </tr>
          </tbody></v-table
        >
      </div>
      <p v-else class="panel-body subtle">В выбранный период восхождений не было.</p>
    </section>
    <p v-if="!report.mountains.length" class="notice">В справочнике ещё нет горных вершин.</p>
    <div class="report-summary">
      <div>
        <strong>{{ report.total_participants }}</strong><span
          >Итого участников по всему отчёту</span
        >
      </div>
    </div>
    <p class="subtle">
      Один альпинист в двух группах учитывается дважды в итоговой сумме участников.
    </p>
  </template>
  <p v-else-if="!loading && !error" class="notice">
    Выберите период и сформируйте отчёт. Для демонстрационных данных подходит июль 2026 года.
  </p>
</template>
