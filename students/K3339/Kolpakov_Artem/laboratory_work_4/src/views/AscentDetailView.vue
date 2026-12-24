<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { mdiPencilOutline, mdiFlagCheckered, mdiTerrain, mdiArrowRight } from '@mdi/js'
import { api, errorMessage } from '@/api/client'
import { isStaff } from '@/api/auth'
import { formatDate, outcome, ascentStatus } from '@/utils/format'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
const route = useRoute()
const ascent = ref(null),
  mountain = ref(null),
  loading = ref(true),
  error = ref('')
async function load() {
  loading.value = true
  error.value = ''
  try {
    ascent.value = (await api.get(`/api/ascents/${route.params.id}/`)).data
    mountain.value = (await api.get(`/api/mountains/${ascent.value.mountain}/`)).data
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
function climberInfo(id) {
  return ascent.value.climbers.find((c) => c.id === id) || {}
}
onMounted(load)
</script>
<template>
  <RouterLink class="back-link" to="/ascents">← Все восхождения</RouterLink>
  <PageHeading
    :title="ascent ? `Группа №${ascent.id} · ${ascent.mountain_name}` : 'Карточка восхождения'"
    :description="ascent ? ascentStatus(ascent) : ''"
    eyebrow="ХРОНИКА ВОСХОЖДЕНИЙ"
    ><template v-if="ascent && isStaff"
      ><v-btn variant="outlined" :prepend-icon="mdiPencilOutline" :to="`/ascents/${ascent.id}/edit`"
        >Редактировать</v-btn
      ><v-btn
        color="primary"
        :prepend-icon="mdiFlagCheckered"
        :to="`/ascents/${ascent.id}/results`"
        >{{ ascent.actual_end_at ? 'Изменить итоги' : 'Внести результаты' }}</v-btn
      ></template
    ></PageHeading
  >
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <template v-if="ascent && !loading && !error">
    <div class="detail-grid">
      <section class="panel">
        <div class="panel-heading">
          <h2>Маршрут и вершина</h2>
          <v-icon :icon="mdiTerrain" color="primary" />
        </div>
        <div class="panel-body">
          <h2>
            {{ mountain.name }} <span class="subtle">{{ mountain.elevation_m }} м</span>
          </h2>
          <p class="subtle mt-2">{{ mountain.country }} · {{ mountain.region }}</p>
          <dl class="definition mt-5">
            <dt>Описание маршрута</dt>
            <dd>{{ ascent.route_description }}</dd>
          </dl>
          <v-btn
            class="mt-5"
            to="/mountains"
            variant="text"
            size="small"
            :append-icon="mdiArrowRight"
            >К справочнику вершин</v-btn
          >
        </div>
      </section>
      <section class="panel">
        <div class="panel-heading">
          <h2>Результат группы</h2>
          <v-chip size="small" :color="ascent.group_success === false ? 'error' : 'primary'">{{
            outcome(ascent.group_success)
          }}</v-chip>
        </div>
        <div class="panel-body">
          <dl class="definition">
            <dt>Пояснение о группе и происшествия</dt>
            <dd>{{ ascent.group_notes || 'Пояснений пока нет' }}</dd>
          </dl>
          <div class="detail-grid mt-6">
            <dl class="definition">
              <dt>Участники</dt>
              <dd>{{ ascent.participants.length }}</dd>
            </dl>
            <dl class="definition">
              <dt>Фактическая продолжительность</dt>
              <dd>
                {{
                  ascent.actual_duration_hours == null
                    ? 'Не определена'
                    : `${ascent.actual_duration_hours} ч`
                }}
              </dd>
            </dl>
          </div>
        </div>
      </section>
    </div>
    <section class="panel section-gap">
      <div class="panel-heading">
        <h2>Расписание восхождения</h2>
        <span class="subtle">Москва · UTC+3</span>
      </div>
      <div class="panel-body">
        <div class="detail-grid">
          <dl class="definition">
            <dt>Плановое начало</dt>
            <dd>{{ formatDate(ascent.planned_start_at) }}</dd>
          </dl>
          <dl class="definition">
            <dt>Плановое окончание</dt>
            <dd>{{ formatDate(ascent.planned_end_at) }}</dd>
          </dl>
          <dl class="definition">
            <dt>Фактическое начало</dt>
            <dd>{{ formatDate(ascent.actual_start_at) }}</dd>
          </dl>
          <dl class="definition">
            <dt>Фактическое окончание</dt>
            <dd>{{ formatDate(ascent.actual_end_at) }}</dd>
          </dl>
        </div>
        <p class="notice mt-5">
          Плановая продолжительность: <strong>{{ ascent.planned_duration_hours }} ч</strong>
        </p>
      </div>
    </section>
    <section class="panel section-gap">
      <div class="panel-heading">
        <h2>Состав группы</h2>
        <span class="subtle">Участников: {{ ascent.participants.length }}</span>
      </div>
      <div v-if="ascent.participants.length" class="table-scroll">
        <v-table class="data-table"
          ><thead>
            <tr>
              <th>Альпинист / клуб</th>
              <th>Адрес</th>
              <th>Личный результат</th>
              <th>Происшествие</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="person in ascent.participants" :key="person.id">
              <td>
                <strong>{{ person.climber_name }}</strong><small>{{
                  climberInfo(person.climber).club_name || 'Без клуба'
                }}</small>
              </td>
              <td>{{ climberInfo(person.climber).address || '—' }}</td>
              <td>
                <v-chip
                  size="small"
                  :color="person.is_successful === false ? 'error' : 'primary'"
                  variant="tonal"
                  >{{ outcome(person.is_successful) }}</v-chip
                >
              </td>
              <td>
                {{ person.incident_type || 'Не зафиксировано'
                }}<small class="pre-wrap">{{ person.incident_details }}</small>
              </td>
            </tr>
          </tbody></v-table
        >
      </div>
      <FeedbackState v-else empty text="Состав группы пока не заполнен" />
    </section>
  </template>
</template>
