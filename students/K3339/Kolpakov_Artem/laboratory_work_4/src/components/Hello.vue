<script>
export default { name: 'Hello' }
</script>
<template>
  <section class="panel practice-card" style="max-width: 760px; margin: 40px auto">
    <div class="eyebrow">ПРАКТИКА 4.2 · ПЕРВЫЙ КОМПОНЕНТ</div>
    <h1>Привет, это твой первый компонент</h1>
    <p class="subtle mt-4">Однофайловый компонент Vue, доступный по маршруту /hi.</p>
    <v-btn color="primary" to="/warriors" class="mt-6">К списку воинов</v-btn
    ><v-btn variant="text" to="/" class="mt-6 ml-3">В приложение</v-btn>
  </section>
</template>
