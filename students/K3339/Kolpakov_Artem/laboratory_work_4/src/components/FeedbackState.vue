<script setup>
defineProps({
  loading: Boolean,
  error: String,
  empty: Boolean,
  text: { type: String, default: 'Здесь пока нет записей' },
})
defineEmits(['retry'])
</script>
<template>
  <v-progress-linear
    v-if="loading"
    indeterminate
    color="primary"
    aria-label="Загрузка данных"
    class="mb-5"
  />
  <v-alert v-if="error" type="error" variant="tonal" class="mb-5" role="alert"
    >{{ error
    }}<template #append
      ><v-btn variant="text" size="small" @click="$emit('retry')">Повторить</v-btn></template
    ></v-alert
  >
  <div v-if="!loading && !error && empty" class="empty-state">
    <span>↟</span>
    <h3>{{ text }}</h3>
    <p>Измените условия поиска или добавьте новую запись.</p>
    <slot />
  </div>
</template>
