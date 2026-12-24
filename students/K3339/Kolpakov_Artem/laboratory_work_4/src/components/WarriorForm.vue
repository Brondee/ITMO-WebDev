<script>
import { api, errorMessage } from '@/api/client'
export default {
  name: 'WarriorForm',
  emits: ['created'],
  data() {
    return {
      warrior: { name: '', race: '' },
      saving: false,
      error: '',
      races: [
        { title: 'student', value: 's' },
        { title: 'developer', value: 'd' },
        { title: 'teamlead', value: 't' },
      ],
    }
  },
  methods: {
    async createWarrior() {
      if (this.saving) return
      this.error = ''
      if (!this.warrior.name.trim() || !this.warrior.race) {
        this.error = 'Укажите имя и расу.'
        return
      }
      this.saving = true
      try {
        await api.post('/practice/warriors/', this.warrior)
        this.warrior = { name: '', race: '' }
        this.$emit('created')
      } catch (e) {
        this.error = errorMessage(e)
      } finally {
        this.saving = false
      }
    },
  },
}
</script>
<template>
  <form @submit.prevent="createWarrior">
    <h2 class="mb-5">Создание воина</h2>
    <v-alert v-if="error" type="error" variant="tonal" role="alert" class="mb-4">{{
      error
    }}</v-alert><v-text-field
      v-model.trim="warrior.name"
      label="Имя воина"
      required
      maxlength="120"
    /><v-select
      v-model="warrior.race"
      label="Раса"
      :items="races"
      :rules="[(v) => !!v || 'Выберите расу']"
    /><v-btn type="submit" color="primary" :loading="saving">Создать воина</v-btn>
  </form>
</template>
