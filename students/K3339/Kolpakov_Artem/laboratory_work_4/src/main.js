import { createApp } from 'vue'
import { createVuetify } from 'vuetify'
import { ru } from 'vuetify/locale'
import { aliases, mdi } from 'vuetify/iconsets/mdi-svg'
import {
  VApp,
  VMain,
  VBtn,
  VIcon,
  VTextField,
  VTextarea,
  VSelect,
  VAutocomplete,
  VAlert,
  VDialog,
  VCard,
  VCardTitle,
  VCardText,
  VCardActions,
  VChip,
  VProgressLinear,
  VSnackbar,
  VDivider,
  VTable,
  VCheckbox,
} from 'vuetify/components'
import 'vuetify/styles'
import './assets/main.css'
import App from './App.vue'
import router from './router'

const vuetify = createVuetify({
  components: {
    VApp,
    VMain,
    VBtn,
    VIcon,
    VTextField,
    VTextarea,
    VSelect,
    VAutocomplete,
    VAlert,
    VDialog,
    VCard,
    VCardTitle,
    VCardText,
    VCardActions,
    VChip,
    VProgressLinear,
    VSnackbar,
    VDivider,
    VTable,
    VCheckbox,
  },
  locale: { locale: 'ru', messages: { ru } },
  icons: { defaultSet: 'mdi', aliases, sets: { mdi } },
  theme: {
    defaultTheme: 'club',
    themes: {
      club: {
        dark: false,
        colors: {
          primary: '#245342',
          secondary: '#a87632',
          background: '#f6f7f3',
          surface: '#ffffff',
          error: '#ac3d38',
          success: '#245342',
        },
      },
    },
  },
  defaults: {
    VBtn: { rounded: 'lg', elevation: 0, style: 'text-transform:none;letter-spacing:0' },
    VTextField: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VTextarea: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VSelect: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VAutocomplete: { variant: 'outlined', density: 'comfortable', color: 'primary' },
    VCard: { rounded: 'lg', elevation: 0, border: true },
  },
})
createApp(App).use(router).use(vuetify).mount('#app')
