<script setup>
import { ref, computed, onMounted } from 'vue'
import { mdiPlus, mdiMagnify } from '@mdi/js'
import { listAll, errorMessage } from '@/api/client'
import { isStaff } from '@/api/auth'
import { ascentStatus } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
import AscentTable from '@/components/AscentTable.vue'
const ascents = ref([]),
  loading = ref(false),
  error = ref(''),
  search = ref(''),
  status = ref('Все')
const filtered = computed(() =>
  [...ascents.value]
    .filter(
      (ascent) =>
        (status.value === 'Все' || ascentStatus(ascent) === status.value) &&
        `${ascent.id} ${ascent.mountain_name} ${ascent.route_description}`
          .toLocaleLowerCase('ru')
          .includes(search.value.toLocaleLowerCase('ru')),
    )
    .sort((a, b) => new Date(b.planned_start_at) - new Date(a.planned_start_at)),
)
async function load() {
  loading.value = true
  error.value = ''
  try {
    ascents.value = await listAll('/api/ascents/')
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
    title="Восхождения"
    description="Планы, состав групп и результаты — вся хроника в одном месте."
    ><v-btn v-if="isStaff" color="primary" :prepend-icon="mdiPlus" to="/ascents/new"
      >Новое восхождение</v-btn
    ></PageHeading
  >
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <section class="panel">
    <div class="directory-toolbar">
      <v-text-field
        v-model="search"
        label="Вершина, маршрут или номер группы"
        :prepend-inner-icon="mdiMagnify"
        hide-details
        density="compact"
      /><v-select
        v-model="status"
        label="Статус"
        :items="['Все', 'Запланировано', 'В пути', 'Завершено']"
        hide-details
        density="compact"
        style="max-width: 210px"
      /><span class="count">Групп: {{ filtered.length }}</span>
    </div>
    <AscentTable v-if="filtered.length" :ascents="filtered" /><FeedbackState
      :loading="loading"
      :empty="!filtered.length && !error"
      text="Восхождения не найдены"
    />
  </section>
</template>
