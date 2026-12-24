import test from 'node:test'
import assert from 'node:assert/strict'
import { toApiDate, toInputDate, validPeriod, ascentStatus, duration } from '../src/utils/format.js'

test('московское время сохраняется независимо от часового пояса компьютера', () => {
  assert.equal(toInputDate('2026-07-01T04:30:00Z'), '2026-07-01T07:30')
  assert.equal(toApiDate('2026-07-01T07:30'), '2026-07-01T07:30:00+03:00')
  assert.equal(new Date(toApiDate('2026-07-01T07:30')).toISOString(), '2026-07-01T04:30:00.000Z')
  assert.equal(toApiDate(''), null)
})
test('обе даты обязательны, однодневный период допустим', () => {
  assert.equal(validPeriod('2026-07-01', '2026-07-01'), true)
  assert.equal(validPeriod('2026-07-02', '2026-07-01'), false)
  assert.equal(validPeriod('', '2026-07-01'), false)
})
test('статус зависит от фактических дат, продолжительность учитывает переход суток', () => {
  assert.equal(ascentStatus({}), 'Запланировано')
  assert.equal(ascentStatus({ actual_start_at: '2026-07-01' }), 'В пути')
  assert.equal(
    ascentStatus({ actual_start_at: '2026-07-01', actual_end_at: '2026-07-02' }),
    'Завершено',
  )
  assert.equal(duration('2026-07-01T23:00:00+03:00', '2026-07-02T03:30:00+03:00'), '4.5 ч')
})
