<script>
import { listAll, errorMessage } from '@/api/client'
import WarriorForm from '@/components/WarriorForm.vue'
import WarriorList from '@/components/WarriorList.vue'
import PageHeading from '@/components/PageHeading.vue'
import FeedbackState from '@/components/FeedbackState.vue'
export default {
  name: 'WarriorsView',
  components: { WarriorForm, WarriorList, PageHeading, FeedbackState },
  data() {
    return { warriors: [], loading: false, error: '' }
  },
  methods: {
    async fetchWarriors() {
      this.loading = true
      this.error = ''
      try {
        this.warriors = await listAll('/practice/warriors/')
      } catch (e) {
        this.error = errorMessage(e)
      } finally {
        this.loading = false
      }
    },
  },
  mounted() {
    this.fetchWarriors()
  },
}
</script>
<template>
  <PageHeading
    title="Портал информации о воинах"
    description="Практика 4.2: компоненты, реактивность, props, события и Axios."
    eyebrow="ВВЕДЕНИЕ ВО VUE.JS"
    ><v-btn variant="outlined" to="/hi">Первый компонент</v-btn></PageHeading
  >
  <div class="detail-grid">
    <section class="panel practice-card"><WarriorForm @created="fetchWarriors" /></section>
    <section class="panel practice-card">
      <div class="d-flex align-center justify-space-between mb-5">
        <h2>Список воинов</h2>
        <v-btn variant="text" size="small" :loading="loading" @click="fetchWarriors"
          >Обновить список</v-btn
        >
      </div>
      <FeedbackState
        :loading="loading"
        :error="error"
        :empty="!warriors.length"
        text="Воинов пока нет"
        @retry="fetchWarriors"
      /><WarriorList :warriors="warriors" />
    </section>
  </div>
</template>
