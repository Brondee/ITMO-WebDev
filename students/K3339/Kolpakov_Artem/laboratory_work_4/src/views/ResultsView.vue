<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, errorMessage } from '@/api/client'
import { toInputDate, toApiDate, duration } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
const route = useRoute(),
  router = useRouter()
const loading = ref(true),
  error = ref(''),
  saving = ref(false),
  saveError = ref(''),
  ascent = ref(null)
const form = ref({
  actual_start_at: '',
  actual_end_at: '',
  group_success: null,
  group_notes: '',
  participants: [],
})
const resultOptions = [
  { title: 'Успешно', value: true },
  { title: 'Неуспешно', value: false },
]
async function load() {
  loading.value = true
  error.value = ''
  try {
    const { data } = await api.get(`/api/ascents/${route.params.id}/`)
    ascent.value = data
    form.value = {
      actual_start_at: toInputDate(data.actual_start_at),
      actual_end_at: toInputDate(data.actual_end_at),
      group_success: data.group_success,
      group_notes: data.group_notes || '',
      participants: data.participants.map((p) => ({
        id: p.id,
        climber_name: p.climber_name,
        is_successful: p.is_successful,
        incident_type: p.incident_type || '',
        incident_details: p.incident_details || '',
      })),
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
  if (
    form.value.group_success === null ||
    form.value.participants.some((p) => p.is_successful === null)
  ) {
    saveError.value = 'Укажите результат группы и каждого участника.'
    return
  }
  if (!form.value.participants.length) {
    saveError.value = 'Сначала добавьте участников через планирование восхождения.'
    return
  }
  if (form.value.actual_end_at < form.value.actual_start_at) {
    saveError.value = 'Фактическое окончание не может быть раньше начала.'
    return
  }
  if (
    form.value.participants.some((p) => p.incident_type.trim()) &&
    !form.value.group_notes.trim()
  ) {
    saveError.value = 'Добавьте подробности происшествия в пояснение о группе.'
    return
  }
  saving.value = true
  try {
    await api.post(`/api/ascents/${route.params.id}/complete/`, {
      ...form.value,
      actual_start_at: toApiDate(form.value.actual_start_at),
      actual_end_at: toApiDate(form.value.actual_end_at),
      participants: form.value.participants.map(({ climber_name, ...participant }) => participant),
    })
    router.push(`/ascents/${route.params.id}`)
  } catch (e) {
    saveError.value = errorMessage(e)
  } finally {
    saving.value = false
  }
}
onMounted(load)
</script>
<template>
  <RouterLink class="back-link" :to="`/ascents/${route.params.id}`"
    >← К карточке восхождения</RouterLink
  >
  <PageHeading
    :title="`Результаты · группа №${route.params.id}`"
    :description="ascent?.mountain_name"
    eyebrow="КАЖДЫЙ ШАГ ИМЕЕТ ЗНАЧЕНИЕ"
  />
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <form v-if="!loading && !error" class="panel form-container" @submit.prevent="save">
    <div class="panel-body">
      <v-alert v-if="saveError" type="error" variant="tonal" role="alert" class="mb-6">{{
        saveError
      }}</v-alert>
      <section class="form-section">
        <h2>01 · Фактические даты и итог</h2>
        <p class="form-note">Время указывается по Москве (UTC+3).</p>
        <div class="form-grid">
          <v-text-field
            v-model="form.actual_start_at"
            label="Фактическое начало"
            type="datetime-local"
            required
          /><v-text-field
            v-model="form.actual_end_at"
            label="Фактическое окончание"
            type="datetime-local"
            :min="form.actual_start_at"
            required
          /><v-select
            v-model="form.group_success"
            label="Результат группы"
            :items="resultOptions"
            :rules="[(v) => v !== null || 'Укажите результат']"
          />
        </div>
        <p class="notice">
          Продолжительность:
          <strong>{{
            duration(toApiDate(form.actual_start_at), toApiDate(form.actual_end_at))
          }}</strong>
        </p>
      </section>
      <section class="form-section">
        <h2>02 · Личные результаты</h2>
        <div
          v-for="(person, index) in form.participants"
          :key="person.id"
          class="participant-result"
        >
          <h3>{{ String(index + 1).padStart(2, '0') }} · {{ person.climber_name }}</h3>
          <div class="form-grid">
            <v-select
              v-model="person.is_successful"
              :label="`Личный результат: ${person.climber_name}`"
              :items="resultOptions"
              :rules="[(v) => v !== null || 'Укажите результат']"
            /><v-text-field
              v-model.trim="person.incident_type"
              :label="`Вид происшествия: ${person.climber_name}`"
              maxlength="100"
              hint="Травма, пропал без вести, летальный исход и т. д."
              persistent-hint
            /><v-textarea
              v-model.trim="person.incident_details"
              :label="`Описание происшествия: ${person.climber_name}`"
              :required="Boolean(person.incident_type)"
              rows="2"
              class="full-width"
            />
          </div>
        </div>
        <p v-if="!form.participants.length" class="notice">
          В группе нет участников.
          <RouterLink :to="`/ascents/${route.params.id}/edit`">Заполните состав группы</RouterLink>.
        </p>
      </section>
      <section class="form-section">
        <h2>03 · Пояснение о группе</h2>
        <v-textarea
          v-model.trim="form.group_notes"
          label="Пояснение о группе"
          rows="4"
          :required="form.participants.some((p) => p.incident_type)"
          hint="Опишите ход восхождения и подробности всех нештатных ситуаций."
          persistent-hint
        />
      </section>
      <div class="form-actions">
        <v-btn :to="`/ascents/${route.params.id}`" variant="text" :disabled="saving">Отмена</v-btn
        ><v-btn
          color="primary"
          type="submit"
          :loading="saving"
          :disabled="!form.participants.length"
          >Сохранить результаты</v-btn
        >
      </div>
    </div>
  </form>
</template>
