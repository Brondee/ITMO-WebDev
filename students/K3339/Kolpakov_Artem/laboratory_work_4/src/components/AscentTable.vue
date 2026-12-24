<script setup>
import { formatDate, ascentStatus, outcome } from '@/utils/format'
defineProps({ ascents: { type: Array, required: true } })
</script>
<template>
  <div class="table-scroll">
    <v-table class="data-table"
      ><thead>
        <tr>
          <th>Группа / вершина</th>
          <th>Начало</th>
          <th>Завершение</th>
          <th>Участники</th>
          <th>Статус</th>
          <th>Результат</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="ascent in ascents" :key="ascent.id">
          <td>
            <RouterLink :to="`/ascents/${ascent.id}`" class="table-link"
              >Группа №{{ ascent.id }}<small>{{ ascent.mountain_name }}</small></RouterLink
            >
          </td>
          <td>
            {{ formatDate(ascent.actual_start_at || ascent.planned_start_at)
            }}<small>{{ ascent.actual_start_at ? 'Фактически' : 'По плану' }}</small>
          </td>
          <td>
            {{ formatDate(ascent.actual_end_at || ascent.planned_end_at)
            }}<small>{{ ascent.actual_end_at ? 'Фактически' : 'По плану' }}</small>
          </td>
          <td>{{ ascent.participants?.length ?? ascent.participants_count ?? 0 }}</td>
          <td>
            <v-chip
              size="small"
              :color="
                ascent.actual_end_at ? 'primary' : ascent.actual_start_at ? 'secondary' : undefined
              "
              variant="tonal"
              >{{ ascentStatus(ascent) }}</v-chip
            >
          </td>
          <td>{{ outcome(ascent.group_success) }}</td>
        </tr>
      </tbody></v-table
    >
  </div>
</template>
