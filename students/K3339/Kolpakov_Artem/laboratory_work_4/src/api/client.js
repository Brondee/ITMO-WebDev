import axios from 'axios'

export const TOKEN_KEY = 'climbing-token'
export const api = axios.create({
  baseURL: (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, ''),
  timeout: 20000,
})

api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Token ${token}`
  return config
})

// На 401 состояние сбрасывается также при запросах из дочерних страниц.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && sessionStorage.getItem(TOKEN_KEY)) {
      sessionStorage.removeItem(TOKEN_KEY)
      window.dispatchEvent(new Event('session-expired'))
    }
    return Promise.reject(error)
  },
)

export async function listAll(path, params = {}) {
  const result = []
  let page = 1
  while (true) {
    const { data } = await api.get(path, { params: { ...params, page } })
    if (Array.isArray(data)) return data
    result.push(...data.results)
    if (!data.next) return result
    page += 1
  }
}

const labels = {
  non_field_errors: 'Ошибка',
  detail: 'Ошибка',
  full_name: 'ФИО',
  name: 'Название',
  email: 'E-mail',
  address: 'Адрес',
  club: 'Клуб',
  elevation_m: 'Высота',
  country: 'Страна',
  city: 'Город',
  region: 'Район',
  phone: 'Телефон',
  contact_person: 'Контактное лицо',
  username: 'Логин',
  password: 'Пароль',
  re_password: 'Повтор пароля',
  current_password: 'Текущий пароль',
  new_password: 'Новый пароль',
  re_new_password: 'Повтор нового пароля',
  new_username: 'Новый логин',
  planned_start_at: 'Плановое начало',
  planned_end_at: 'Плановое окончание',
  actual_start_at: 'Фактическое начало',
  actual_end_at: 'Фактическое окончание',
  group_notes: 'Пояснение о группе',
  participants: 'Результаты участников',
  participant_ids: 'Состав группы',
  mountain: 'Вершина',
  route_description: 'Маршрут',
  group_success: 'Результат группы',
}

export function errorMessage(error) {
  if (!error.response)
    return 'Сервер недоступен. Проверьте подключение, адрес API и настройки CORS.'
  if (error.response.status === 401) return 'Сессия истекла. Войдите в систему ещё раз.'
  if (error.response.status === 403) return 'Для этого действия нужны права сотрудника клуба.'
  function flatten(value, prefix = '') {
    if (Array.isArray(value)) return value.flatMap((item) => flatten(item, prefix))
    if (value && typeof value === 'object')
      return Object.entries(value).flatMap(([key, item]) => flatten(item, labels[key] || key))
    return [`${prefix ? prefix + ': ' : ''}${value}`]
  }
  return flatten(error.response.data).join(' • ') || `Ошибка сервера (${error.response.status}).`
}
