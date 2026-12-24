<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, listAll, errorMessage } from '@/api/client'
import { toInputDate, toApiDate, duration } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
const route = useRoute(),
  router = useRouter()
const mountains = ref([]),
  climbers = ref([]),
  loading = ref(true),
  error = ref(''),
  saving = ref(false),
  saveError = ref('')
const form = ref({
  mountain: null,
  route_description: '',
  planned_start_at: '',
  planned_end_at: '',
  participant_ids: [],
  actual_start_at: '',
})
const completed = ref(false)
const editing = computed(() => Boolean(route.params.id))
async function load() {
  loading.value = true
  error.value = ''
  try {
    ;[mountains.value, climbers.value] = await Promise.all([
      listAll('/api/mountains/'),
      listAll('/api/climbers/'),
    ])
    if (editing.value) {
      const { data } = await api.get(`/api/ascents/${route.params.id}/`)
      completed.value = Boolean(data.actual_end_at)
      form.value = {
        mountain: data.mountain,
        route_description: data.route_description,
        planned_start_at: toInputDate(data.planned_start_at),
        planned_end_at: toInputDate(data.planned_end_at),
        actual_start_at: toInputDate(data.actual_start_at),
        participant_ids: data.participants.map((row) => row.climber),
      }
    }
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
async function save() {
  if (saving.value) return
  saveError.value = ''
  if (!form.value.mountain || !form.value.participant_ids.length) {
    saveError.value = 'Выберите вершину и хотя бы одного участника.'
    return
  }
  if (!form.value.planned_start_at || form.value.planned_end_at <= form.value.planned_start_at) {
    saveError.value = 'Плановое окончание должно быть позже начала.'
    return
  }
  saving.value = true
  try {
    const payload = {
      ...form.value,
      planned_start_at: toApiDate(form.value.planned_start_at),
      planned_end_at: toApiDate(form.value.planned_end_at),
      actual_start_at: toApiDate(form.value.actual_start_at),
    }
    const { data } = editing.value
      ? await api.patch(`/api/ascents/${route.params.id}/`, payload)
      : await api.post('/api/ascents/', payload)
    router.push(`/ascents/${data.id}`)
  } catch (e) {
    saveError.value = errorMessage(e)
  } finally {
    saving.value = false
  }
}
onMounted(load)
</script>
<template>
  <RouterLink class="back-link" :to="editing ? `/ascents/${route.params.id}` : '/ascents'"
    >← К восхождениям</RouterLink
  >
  <PageHeading
    :title="editing ? `Планирование · группа №${route.params.id}` : 'Новое восхождение'"
    description="Выберите вершину, опишите маршрут и соберите команду."
    eyebrow="СЛЕДУЮЩАЯ ВЕРШИНА"
  />
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <form v-if="!loading && !error" class="panel form-container" @submit.prevent="save">
    <div class="panel-body">
      <v-alert v-if="saveError" type="error" variant="tonal" role="alert" class="mb-6">{{
        saveError
      }}</v-alert>
      <v-alert v-if="completed" type="info" variant="tonal" class="mb-6"
        >Восхождение завершено. При изменении состава проверьте результаты участников.</v-alert
      >
      <section class="form-section">
        <h2>01 · Вершина и маршрут</h2>
        <v-autocomplete
          v-model="form.mountain"
          label="Горная вершина"
          :items="
            mountains.map((m) => ({ ...m, title: `${m.name} · ${m.elevation_m} м · ${m.country}` }))
          "
          item-title="title"
          item-value="id"
          :rules="[(v) => !!v || 'Выберите вершину']"
        /><v-textarea
          v-model.trim="form.route_description"
          label="Описание маршрута"
          rows="3"
          required
        />
        <p v-if="!mountains.length" class="notice">
          Сначала <RouterLink to="/mountains">добавьте вершину</RouterLink> в справочник.
        </p>
      </section>
      <section class="form-section">
        <h2>02 · Расписание</h2>
        <p class="form-note">
          Все даты и время — Москва (UTC+3). Продолжительность рассчитывается автоматически.
        </p>
        <div class="form-grid">
          <v-text-field
            v-model="form.planned_start_at"
            label="Плановое начало"
            type="datetime-local"
            required
          /><v-text-field
            v-model="form.planned_end_at"
            label="Плановое окончание"
            type="datetime-local"
            :min="form.planned_start_at"
            required
          /><v-text-field
            v-if="editing && !completed"
            v-model="form.actual_start_at"
            label="Фактическое начало"
            type="datetime-local"
            hint="Заполните, когда группа выйдет на маршрут"
            persistent-hint
          />
        </div>
        <p class="notice">
          Плановая продолжительность:
          <strong>{{
            duration(toApiDate(form.planned_start_at), toApiDate(form.planned_end_at))
          }}</strong>
        </p>
      </section>
      <section class="form-section">
        <h2>03 · Состав группы</h2>
        <v-autocomplete
          v-model="form.participant_ids"
          label="Участники восхождения"
          :items="
            climbers.map((c) => ({ ...c, title: `${c.full_name} · ${c.club_name || 'Без клуба'}` }))
          "
          item-title="title"
          item-value="id"
          multiple
          chips
          closable-chips
          :rules="[(v) => v.length > 0 || 'Выберите хотя бы одного участника']"
        />
        <p class="form-note">
          Выбрано участников: {{ form.participant_ids.length }}. Можно включать альпинистов из
          разных клубов.
        </p>
        <p v-if="!climbers.length" class="notice">
          Сначала <RouterLink to="/climbers">добавьте альпинистов</RouterLink> в справочник.
        </p>
      </section>
      <div class="form-actions">
        <v-btn
          variant="text"
          :to="editing ? `/ascents/${route.params.id}` : '/ascents'"
          :disabled="saving"
          >Отмена</v-btn
        ><v-btn
          color="primary"
          type="submit"
          :loading="saving"
          :disabled="!mountains.length || !climbers.length"
          >{{ editing ? 'Сохранить изменения' : 'Создать восхождение' }}</v-btn
        >
      </div>
    </div>
  </form>
</template>
