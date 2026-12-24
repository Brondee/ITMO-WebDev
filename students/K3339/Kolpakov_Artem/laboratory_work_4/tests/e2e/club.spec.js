import { test, expect } from '@playwright/test'
import path from 'node:path'

const screenshots = path.resolve('../../../../docs/lr4/images')
const password = 'Lab4-E2E-9371!'

async function login(page, username = 'e2e_admin', pass = password) {
  await page.goto('/login')
  await page.getByLabel('Логин', { exact: true }).fill(username)
  await page.getByLabel('Пароль', { exact: true }).fill(pass)
  await page.getByRole('button', { name: 'Войти', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Обзор клуба', exact: true })).toBeVisible()
}

async function screenshot(page, name) {
  await page.evaluate(() => window.scrollTo(0, 0))
  await page.screenshot({
    path: `${screenshots}/${name}.png`,
    fullPage: true,
    animations: 'disabled',
  })
}

async function choose(page, label, name) {
  const input = page.getByRole('combobox', { name: label, exact: true })
  await input.focus()
  await input.press('ArrowDown')
  await page.getByRole('option', { name, exact: false }).click()
  if ((await input.getAttribute('aria-expanded')) === 'true') await input.press('Escape')
}

test('администратор: справочники, состав группы, итоги, аналитика и отчёт', async ({ page }) => {
  test.setTimeout(90000)
  const errors = []
  page.on('pageerror', (error) => errors.push(error.message))
  await login(page)
  await expect(page.locator('.stat-number').first()).toHaveText('3')
  await screenshot(page, 'overview')

  await page.goto('/reports')
  await page.getByRole('button', { name: 'Сформировать отчёт' }).click()
  await expect(page.locator('.report-summary').first().locator('strong')).toHaveText([
    '2',
    '4',
    '3',
  ])
  await expect(page.getByText('В выбранный период восхождений не было.')).toHaveCount(2)
  await screenshot(page, 'report')
  await page.emulateMedia({ media: 'print' })
  await expect(page.locator('.sidebar')).toBeHidden()
  await expect(page.locator('.report-summary').first()).toBeVisible()
  await page.pdf({
    path: 'test-results/report-preview.pdf',
    format: 'A4',
    landscape: true,
    printBackground: true,
  })
  await page.emulateMedia({ media: 'screen' })

  await page.goto('/clubs')
  await page.getByRole('button', { name: 'Добавить клуб', exact: true }).click()
  const dialog = page.getByRole('dialog')
  for (const [label, value] of Object.entries({
    Название: 'Тестовый клуб',
    Страна: 'Россия',
    Город: 'Казань',
    'Контактное лицо': 'Тестовый администратор',
    'E-mail': 'test-club@example.com',
    Телефон: '+79001112233',
  }))
    await dialog.getByLabel(label, { exact: true }).fill(value)
  await dialog.getByRole('button', { name: 'Сохранить', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Тестовый клуб', exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Редактировать Тестовый клуб', exact: true }).click()
  await dialog.getByLabel('Город', { exact: true }).fill('Санкт-Петербург')
  await dialog.getByRole('button', { name: 'Сохранить', exact: true }).click()
  await expect(page.getByRole('row').filter({ hasText: 'Тестовый клуб' })).toContainText(
    'Санкт-Петербург',
  )

  await page.goto('/climbers')
  await page.getByRole('button', { name: 'Добавить альпиниста', exact: true }).click()
  await dialog.getByLabel('ФИО', { exact: true }).fill('Тестовый Альпинист')
  await dialog.getByLabel('Адрес', { exact: true }).fill('Казань, ул. Тестовая, д. 4')
  await choose(page, 'Клуб', 'Тестовый клуб')
  await dialog.getByRole('button', { name: 'Сохранить', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Тестовый Альпинист', exact: true })).toBeVisible()
  await screenshot(page, 'climbers')

  await page.goto('/mountains')
  await page.getByRole('button', { name: 'Добавить вершину', exact: true }).click()
  for (const [label, value] of Object.entries({
    Название: 'Тестовая вершина',
    'Высота, м': '3200',
    Страна: 'Россия',
    Район: 'Алтай',
  }))
    await dialog.getByLabel(label, { exact: true }).fill(value)
  await dialog.getByRole('button', { name: 'Сохранить', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Тестовая вершина', exact: true })).toBeVisible()

  await page.goto('/ascents/new')
  await choose(page, 'Горная вершина', 'Тестовая вершина')
  await page
    .getByLabel('Описание маршрута', { exact: true })
    .fill('Учебный маршрут через северный перевал')
  await page.getByLabel('Плановое начало', { exact: true }).fill('2026-08-01T06:00')
  await page.getByLabel('Плановое окончание', { exact: true }).fill('2026-08-03T18:00')
  await choose(page, 'Участники восхождения', 'Тестовый Альпинист')
  await choose(page, 'Участники восхождения', 'Олег Иванов')
  await screenshot(page, 'planning')
  await page.getByRole('button', { name: 'Создать восхождение', exact: true }).click()
  await expect(page.getByRole('heading', { name: /Группа №\d+ · Тестовая вершина/ })).toBeVisible()
  await expect(page.getByText('Участников: 2', { exact: true })).toBeVisible()
  const detailUrl = page.url()
  await page.getByRole('link', { name: 'Редактировать', exact: true }).click()
  await page
    .getByLabel('Описание маршрута', { exact: true })
    .fill('Уточнённый учебный маршрут через северный перевал')
  await page.getByRole('button', { name: 'Сохранить изменения', exact: true }).click()
  await expect(
    page.getByText('Уточнённый учебный маршрут через северный перевал', { exact: true }),
  ).toBeVisible()

  await page.getByRole('link', { name: 'Внести результаты', exact: true }).click()
  await page.getByLabel('Фактическое начало', { exact: true }).fill('2026-08-01T07:00')
  await page.getByLabel('Фактическое окончание', { exact: true }).fill('2026-08-02T18:00')
  await choose(page, 'Результат группы', 'Неуспешно')
  await choose(page, 'Личный результат: Тестовый Альпинист', 'Неуспешно')
  await choose(page, 'Личный результат: Олег Иванов', 'Неуспешно')
  await page.getByLabel('Вид происшествия: Тестовый Альпинист', { exact: true }).fill('травма')
  await page
    .getByLabel('Описание происшествия: Тестовый Альпинист', { exact: true })
    .fill('Растяжение голеностопа, оказана первая помощь.')
  await page
    .getByLabel('Пояснение о группе', { exact: true })
    .fill('Группа вернулась раньше срока из-за травмы участника.')
  await screenshot(page, 'results')
  await page.getByRole('button', { name: 'Сохранить результаты', exact: true }).click()
  await expect(page).toHaveURL(detailUrl)
  await expect(
    page.getByText('Группа вернулась раньше срока из-за травмы участника.'),
  ).toBeVisible()
  await expect(page.getByText('Растяжение голеностопа, оказана первая помощь.')).toBeVisible()
  await screenshot(page, 'ascent')

  await page.goto('/analytics')
  const options = [
    '1. Альпинисты за период',
    '2. Восхождения за период',
    '3. Альпинисты на каждой горе',
    '4. Вершины без восхождений',
    '5. Восхождения альпинистов по вершинам',
  ]
  for (const name of options) {
    await choose(page, 'Запрос', name)
    await page.getByRole('button', { name: 'Выполнить запрос', exact: true }).click()
    await expect(
      page.getByRole('heading', { name: 'Результат запроса', exact: true }),
    ).toBeVisible()
  }
  await screenshot(page, 'analytics')
  await page.goto('/climbers')
  await page.getByRole('button', { name: 'Тестовый Альпинист', exact: true }).click()
  await expect(dialog.getByRole('link', { name: /Группа №/ })).toHaveCount(1)
  await dialog.getByRole('button', { name: 'Закрыть', exact: true }).click()
  await page.getByRole('button', { name: 'Удалить Тестовый Альпинист', exact: true }).click()
  await dialog.getByRole('button', { name: 'Удалить', exact: true }).click()
  await expect(dialog.getByRole('alert')).toContainText('используется в хронике')
  await dialog.getByRole('button', { name: 'Отмена', exact: true }).click()

  await page.goto('/warriors')
  await page.getByLabel('Имя воина', { exact: true }).fill('Воин практики 4.2')
  await choose(page, 'Раса', 'developer')
  await page.getByRole('button', { name: 'Создать воина', exact: true }).click()
  await expect(page.locator('.practice-list')).toContainText('Воин практики 4.2')
  await screenshot(page, 'practice42')
  expect(errors).toEqual([])
})

test('регистрация, изменение учётных данных, смена пароля и выход', async ({ page }) => {
  await page.goto('/register')
  await page.getByLabel('Логин', { exact: true }).fill('new_climber')
  await page.getByLabel('E-mail', { exact: true }).fill('new@example.com')
  await page.getByLabel('Пароль', { exact: true }).fill(password)
  await page.getByLabel('Повтор пароля', { exact: true }).fill(password)
  await page.getByRole('button', { name: 'Зарегистрироваться', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Обзор клуба', exact: true })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Новое восхождение', exact: true })).toHaveCount(0)
  await page.goto('/profile')
  await page.getByLabel('E-mail', { exact: true }).fill('updated@example.com')
  await page.getByRole('button', { name: 'Сохранить e-mail', exact: true }).click()
  await expect(page.getByText('Учётные данные сохранены.', { exact: true })).toBeVisible()
  await page.getByLabel('Новый логин', { exact: true }).fill('renamed_climber')
  await page.getByLabel('Текущий пароль', { exact: true }).first().fill(password)
  await page.getByRole('button', { name: 'Изменить логин', exact: true }).click()
  await expect(page.locator('.profile-copy strong')).toHaveText('renamed_climber')
  await page.reload()
  await expect(page.getByLabel('E-mail', { exact: true })).toHaveValue('updated@example.com')
  await page.getByLabel('Текущий пароль', { exact: true }).last().fill(password)
  await page.getByLabel('Новый пароль', { exact: true }).fill('New-Password-9371!')
  await page.getByLabel('Повтор нового пароля', { exact: true }).fill('New-Password-9371!')
  await page.getByRole('button', { name: 'Изменить пароль', exact: true }).click()
  await expect(page).toHaveURL(/\/login/)
  await login(page, 'renamed_climber', 'New-Password-9371!')
  await page.getByRole('button', { name: 'Выйти из системы', exact: true }).click()
  await expect(page).toHaveURL(/\/login/)
  await page.goto('/reports')
  await expect(page).toHaveURL(/\/login\?next=/)
})

test('права читателя, мобильная навигация, отсутствие переполнения и истечение сессии', async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await login(page, 'e2e_reader')
  await expect(page.getByRole('link', { name: 'Новое восхождение', exact: true })).toHaveCount(0)
  await page.getByRole('button', { name: 'Открыть меню', exact: true }).click()
  await page.getByRole('navigation').getByRole('link', { name: 'Альпинисты', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Альпинисты', exact: true })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Добавить альпиниста', exact: true })).toHaveCount(
    0,
  )
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(
    true,
  )
  await screenshot(page, 'mobile')
  await page.goto('/ascents/new')
  await expect(page).toHaveURL('http://127.0.0.1:15173/')
  await page.evaluate(() => sessionStorage.setItem('climbing-token', 'invalid-token'))
  await page.goto('/reports')
  await expect(page).toHaveURL(/\/login/)
})

test('записи за пределами первой страницы API доступны в справочнике и составе группы', async ({
  page,
  request,
}) => {
  const response = await request.post('http://127.0.0.1:18000/auth/token/login/', {
    data: { username: 'e2e_admin', password },
  })
  expect(response.ok()).toBeTruthy()
  const { auth_token } = await response.json()
  for (let index = 0; index < 23; index += 1) {
    const created = await request.post('http://127.0.0.1:18000/api/climbers/', {
      headers: { Authorization: `Token ${auth_token}` },
      data: { full_name: `Ярослав ${String(index).padStart(2, '0')}`, address: 'Москва' },
    })
    expect(created.status()).toBe(201)
  }
  await login(page)
  await page.goto('/climbers')
  await page.getByLabel('Поиск по справочнику', { exact: true }).fill('Ярослав 22')
  await expect(page.getByRole('button', { name: 'Ярослав 22', exact: true })).toBeVisible()
  await page.goto('/ascents/new')
  await choose(page, 'Участники восхождения', 'Ярослав 22')
  await expect(page.getByText('Выбрано участников: 1.', { exact: false })).toBeVisible()
})
