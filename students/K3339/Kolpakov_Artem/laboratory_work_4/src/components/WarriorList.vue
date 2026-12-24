<script>
export default {
  name: 'WarriorList',
  props: { warriors: { type: Array, required: true } },
  methods: {
    raceName(race) {
      return { s: 'student', d: 'developer', t: 'teamlead' }[race] || race
    },
  },
}
</script>
<template>
  <ul class="practice-list">
    <li v-for="warrior in warriors" :key="warrior.id">
      <strong>{{ warrior.name }}</strong><small
        >Раса: {{ raceName(warrior.race) }} · ID: {{ warrior.id }}</small
      >
    </li>
  </ul>
</template>
