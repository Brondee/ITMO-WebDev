export function formatDate(value) {
  return value
    ? new Intl.DateTimeFormat('ru-RU', {
        dateStyle: 'medium',
        timeStyle: 'short',
        timeZone: 'Europe/Moscow',
      }).format(new Date(value))
    : 'Не указано'
}

// datetime-local не содержит часовой пояс. Формы используют явно Москву, как API.
export function toInputDate(value) {
  if (!value) return ''
  const parts = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Europe/Moscow',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).format(new Date(value))
  return parts.replace(' ', 'T')
}

export function toApiDate(value) {
  return value ? `${value}:00+03:00` : null
}
export function outcome(value) {
  return value === true ? 'Успешно' : value === false ? 'Неуспешно' : 'Не определён'
}
export function ascentStatus(ascent) {
  return ascent.actual_end_at ? 'Завершено' : ascent.actual_start_at ? 'В пути' : 'Запланировано'
}
export function validPeriod(from, to) {
  return Boolean(from && to && from <= to)
}
export function duration(start, end) {
  if (!start || !end) return '—'
  const hours = (new Date(end) - new Date(start)) / 3600000
  return hours >= 0 ? `${Number(hours.toFixed(1))} ч` : 'Проверьте даты'
}
