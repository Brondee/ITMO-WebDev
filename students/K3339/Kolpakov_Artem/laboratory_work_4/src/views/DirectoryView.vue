<script setup>
import { ref, computed, onMounted } from 'vue'
import { mdiPlus, mdiMagnify, mdiPencilOutline, mdiTrashCanOutline, mdiArrowRight } from '@mdi/js'
import { api, listAll, errorMessage } from '@/api/client'
import { isStaff } from '@/api/auth'
import { directories } from '@/utils/directories'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
import AscentTable from '@/components/AscentTable.vue'
const props = defineProps({ resource: { type: String, required: true } })
const config = computed(() => directories[props.resource])
const rows = ref([]),
  clubs = ref([])
const loading = ref(false),
  error = ref(''),
  search = ref('')
const editing = ref(false),
  form = ref({}),
  editId = ref(null),
  saving = ref(false),
  formError = ref('')
const deleting = ref(null),
  deleteError = ref('')
const selected = ref(null),
  related = ref([]),
  relatedLoading = ref(false),
  relatedError = ref('')
const success = ref('')
const filtered = computed(() =>
  rows.value.filter((row) =>
    config.value.columns.some((col) =>
      String(row[col.key] ?? '')
        .toLocaleLowerCase('ru')
        .includes((search.value || '').toLocaleLowerCase('ru')),
    ),
  ),
)
async function load() {
  error.value = ''
  loading.value = true
  try {
    rows.value = await listAll(`/api/${props.resource}/`)
    if (props.resource === 'climbers') clubs.value = await listAll('/api/clubs/')
  } catch (e) {
    error.value = errorMessage(e)
  } finally {
    loading.value = false
  }
}
function openForm(row = null) {
  editId.value = row?.id ?? null
  form.value = Object.fromEntries(
    config.value.fields.map((field) => [
      field.key,
      row?.[field.key] ?? (field.type === 'club' ? null : ''),
    ]),
  )
  formError.value = ''
  editing.value = true
}
function openDelete(row) {
  deleting.value = row
  deleteError.value = ''
}
async function save() {
  if (saving.value) return
  saving.value = true
  formError.value = ''
  try {
    const data = { ...form.value }
    if (props.resource === 'mountains') data.elevation_m = Number(data.elevation_m)
    const path = `/api/${props.resource}/`
    if (editId.value) await api.patch(`${path}${editId.value}/`, data)
    else await api.post(path, data)
    editing.value = false
    success.value = 'Запись сохранена.'
    await load()
  } catch (e) {
    formError.value = errorMessage(e)
  } finally {
    saving.value = false
  }
}
async function remove() {
  if (saving.value) return
  saving.value = true
  deleteError.value = ''
  try {
    await api.delete(`/api/${props.resource}/${deleting.value.id}/`)
    deleting.value = null
    success.value = 'Запись удалена.'
    await load()
  } catch (e) {
    deleteError.value = errorMessage(e)
  } finally {
    saving.value = false
  }
}
async function showDetails(row) {
  selected.value = row
  related.value = []
  relatedError.value = ''
  relatedLoading.value = true
  try {
    if (props.resource === 'clubs')
      related.value = (await listAll('/api/climbers/')).filter((climber) => climber.club === row.id)
    else
      related.value = (await listAll('/api/ascents/')).filter((ascent) =>
        props.resource === 'mountains'
          ? ascent.mountain === row.id
          : ascent.participants.some((person) => person.climber === row.id),
      )
  } catch (e) {
    relatedError.value = errorMessage(e)
  } finally {
    relatedLoading.value = false
  }
}
onMounted(load)
</script>
<template>
  <PageHeading :title="config.title" :description="config.description"
    ><v-btn v-if="isStaff" color="primary" :prepend-icon="mdiPlus" @click="openForm()">{{
      config.add
    }}</v-btn></PageHeading
  >
  <div v-if="!isStaff" class="read-only-note">
    Вы просматриваете хронику. Изменять данные может сотрудник клуба.
  </div>
  <FeedbackState :loading="loading" :error="error" @retry="load" />
  <section class="panel">
    <div class="directory-toolbar">
      <v-text-field
        v-model="search"
        :prepend-inner-icon="mdiMagnify"
        label="Поиск по справочнику"
        hide-details
        density="compact"
        clearable
        @click:clear="search = ''"
      /><span class="count">Найдено: {{ filtered.length }} / {{ rows.length }}</span>
    </div>
    <div v-if="filtered.length" class="table-scroll">
      <v-table class="data-table"
        ><thead>
          <tr>
            <th v-for="col in config.columns" :key="col.key">{{ col.label }}</th>
            <th v-if="isStaff">Действия</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in filtered" :key="row.id">
            <td v-for="(col, index) in config.columns" :key="col.key">
              <button v-if="index === 0" class="table-link text-left" @click="showDetails(row)">
                {{ row[col.key] }}</button><span v-else>{{
                row[col.key] ?? (col.key === 'club_name' ? 'Без клуба' : '—')
              }}</span>
            </td>
            <td v-if="isStaff">
              <div class="table-actions">
                <v-btn
                  variant="text"
                  size="small"
                  :icon="mdiPencilOutline"
                  :aria-label="`Редактировать ${row.name || row.full_name}`"
                  @click="openForm(row)"
                /><v-btn
                  variant="text"
                  size="small"
                  color="error"
                  :icon="mdiTrashCanOutline"
                  :aria-label="`Удалить ${row.name || row.full_name}`"
                  @click="openDelete(row)"
                />
              </div>
            </td>
          </tr></tbody
      ></v-table>
    </div>
    <FeedbackState
      :loading="loading"
      :empty="!filtered.length && !error"
      :text="search ? 'Ничего не найдено' : 'Справочник пока пуст'"
    />
  </section>
  <p class="subtle mt-4">
    Нажмите на имя или название, чтобы открыть карточку и связанную историю.
  </p>
  <v-dialog v-model="editing" max-width="680" :persistent="saving"
    ><v-card
      ><form @submit.prevent="save">
        <v-card-title class="pt-6 px-6">{{
          editId ? `Редактировать: ${config.singular.toLocaleLowerCase('ru')}` : config.add
        }}</v-card-title><v-card-text
          ><v-alert v-if="formError" type="error" variant="tonal" role="alert" class="mb-5">{{
            formError
          }}</v-alert>
          <div class="form-grid">
            <template v-for="field in config.fields" :key="field.key"
              ><v-select
                v-if="field.type === 'club'"
                v-model="form[field.key]"
                :label="field.label"
                :items="clubs"
                item-title="name"
                item-value="id"
                clearable
                hint="Можно оставить без клуба"
                persistent-hint
                :class="{ 'full-width': field.full }" /><v-textarea
                v-else-if="field.type === 'textarea'"
                v-model.trim="form[field.key]"
                :label="field.label"
                :required="!field.optional"
                rows="3"
                :class="{ 'full-width': field.full }" /><v-text-field
                v-else
                v-model="form[field.key]"
                :label="field.label"
                :type="field.type || 'text'"
                :required="!field.optional"
                :maxlength="field.max"
                :min="field.type === 'number' ? 1 : undefined"
                :step="field.type === 'number' ? 1 : undefined"
                :max="field.type === 'number' ? 2147483647 : undefined"
                :class="{ 'full-width': field.full }"
            /></template></div></v-card-text
        ><v-card-actions class="px-6 pb-6"
          ><v-btn :disabled="saving" @click="editing = false">Отмена</v-btn
          ><v-btn color="primary" variant="flat" type="submit" :loading="saving"
            >Сохранить</v-btn
          ></v-card-actions
        >
      </form></v-card
    ></v-dialog
  >
  <v-dialog
    :model-value="Boolean(deleting)"
    max-width="460"
    :persistent="saving"
    @update:model-value="!saving && (deleting = null)"
    ><v-card
      ><v-card-title class="pt-6 px-6">Удалить запись?</v-card-title
      ><v-card-text
        ><p>«{{ deleting?.name || deleting?.full_name }}» будет удалён из справочника.</p>
        <p v-if="resource === 'clubs'" class="subtle mt-3">
          Альпинисты сохранятся, их связь с этим клубом будет снята.
        </p>
        <p v-else class="subtle mt-3">
          Сервер сохранит запись, если она используется в хронике восхождений.
        </p>
        <v-alert v-if="deleteError" type="error" variant="tonal" role="alert" class="mt-4">{{
          deleteError
        }}</v-alert></v-card-text
      ><v-card-actions class="px-6 pb-6"
        ><v-btn :disabled="saving" @click="deleting = null">Отмена</v-btn
        ><v-btn color="error" variant="flat" :loading="saving" @click="remove"
          >Удалить</v-btn
        ></v-card-actions
      ></v-card
    ></v-dialog
  >
  <v-dialog :model-value="Boolean(selected)" max-width="1000" @update:model-value="selected = null"
    ><v-card v-if="selected"
      ><v-card-title class="pt-6 px-6">{{ selected.name || selected.full_name }}</v-card-title
      ><v-card-text
        ><div class="detail-grid mb-6">
          <dl v-for="col in config.columns.slice(1)" :key="col.key" class="definition">
            <dt>{{ col.label }}</dt>
            <dd>{{ selected[col.key] ?? 'Без клуба' }}</dd>
          </dl>
        </div>
        <h2 class="mb-4">{{ resource === 'clubs' ? 'Участники клуба' : 'История восхождений' }}</h2>
        <FeedbackState
          :loading="relatedLoading"
          :error="relatedError"
          :empty="!related.length"
          :text="resource === 'clubs' ? 'Участники не добавлены' : 'Восхождений пока нет'"
          @retry="showDetails(selected)" /><template v-if="resource === 'clubs'"
          ><div v-for="climber in related" :key="climber.id" class="quick-link mx-0">
            <span
              ><strong>{{ climber.full_name }}</strong
              ><small>{{ climber.address }}</small></span
            >
          </div></template
        ><AscentTable v-else-if="related.length" :ascents="related" /></v-card-text
      ><v-card-actions class="px-6 pb-6"
        ><v-btn
          v-if="resource === 'clubs'"
          to="/climbers"
          :append-icon="mdiArrowRight"
          @click="selected = null"
          >К альпинистам</v-btn
        ><v-btn @click="selected = null">Закрыть</v-btn></v-card-actions
      ></v-card
    ></v-dialog
  >
  <v-snackbar :model-value="Boolean(success)" color="primary" @update:model-value="success = ''">{{
    success
  }}</v-snackbar>
</template>
