export const directories = {
  clubs: {
    title: 'Альпинистские клубы',
    singular: 'Клуб',
    add: 'Добавить клуб',
    description: 'Клубы, которые объединяют участников ваших восхождений.',
    fields: [
      { key: 'name', label: 'Название', max: 150 },
      { key: 'country', label: 'Страна', max: 100 },
      { key: 'city', label: 'Город', max: 100 },
      { key: 'contact_person', label: 'Контактное лицо', max: 150 },
      { key: 'email', label: 'E-mail', type: 'email', max: 254 },
      { key: 'phone', label: 'Телефон', type: 'tel', max: 30 },
    ],
    columns: [
      { key: 'name', label: 'Клуб' },
      { key: 'country', label: 'Страна' },
      { key: 'city', label: 'Город' },
      { key: 'contact_person', label: 'Контактное лицо' },
      { key: 'email', label: 'E-mail' },
      { key: 'phone', label: 'Телефон' },
    ],
  },
  climbers: {
    title: 'Альпинисты',
    singular: 'Альпинист',
    add: 'Добавить альпиниста',
    description: 'Личные данные, клубы и история восхождений каждого участника.',
    fields: [
      { key: 'full_name', label: 'ФИО', max: 150, full: true },
      { key: 'address', label: 'Адрес', type: 'textarea', full: true },
      { key: 'club', label: 'Клуб', type: 'club', optional: true, full: true },
    ],
    columns: [
      { key: 'full_name', label: 'Альпинист' },
      { key: 'address', label: 'Адрес' },
      { key: 'club_name', label: 'Клуб' },
    ],
  },
  mountains: {
    title: 'Горные вершины',
    singular: 'Вершина',
    add: 'Добавить вершину',
    description: 'География клуба: от знакомых маршрутов до новых высот.',
    fields: [
      { key: 'name', label: 'Название', max: 150 },
      { key: 'elevation_m', label: 'Высота, м', type: 'number' },
      { key: 'country', label: 'Страна', max: 100 },
      { key: 'region', label: 'Район', max: 150 },
    ],
    columns: [
      { key: 'name', label: 'Вершина' },
      { key: 'elevation_m', label: 'Высота, м' },
      { key: 'country', label: 'Страна' },
      { key: 'region', label: 'Район' },
    ],
  },
}
