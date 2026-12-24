<script setup>
import { computed } from 'vue'
import { validPeriod } from '@/utils/format'
const props = defineProps({
  modelValue: Object,
  loading: Boolean,
  label: { type: String, default: 'Показать' },
})
const emit = defineEmits(['update:modelValue', 'submit'])
const valid = computed(() => validPeriod(props.modelValue.date_from, props.modelValue.date_to))
function update(field, value) {
  emit('update:modelValue', { ...props.modelValue, [field]: value })
}
</script>
<template>
  <form class="period-filter" @submit.prevent="valid && emit('submit')">
    <v-text-field
      :model-value="modelValue.date_from"
      label="Дата с"
      type="date"
      :max="modelValue.date_to || undefined"
      hide-details
      required
      @update:model-value="update('date_from', $event)"
    />
    <span class="period-divider">—</span>
    <v-text-field
      :model-value="modelValue.date_to"
      label="Дата по"
      type="date"
      :min="modelValue.date_from || undefined"
      hide-details
      required
      @update:model-value="update('date_to', $event)"
    />
    <v-btn type="submit" color="primary" height="48" :loading="loading" :disabled="!valid">{{
      label
    }}</v-btn>
    <p v-if="!valid" class="period-hint">
      Выберите обе даты: начало периода должно быть не позже окончания.
    </p>
  </form>
</template>
