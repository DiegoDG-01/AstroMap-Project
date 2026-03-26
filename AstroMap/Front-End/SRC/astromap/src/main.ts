// import SimpleAnalytics from "simple-analytics-vue";

// Vue 3
import App from './App.vue'
import router from './router'
import { createApp } from 'vue'

// Utilities
import axios from 'axios'
import { createPinia } from 'pinia'

// Third party libraries
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap/dist/js/bootstrap.min.js'

// import default css
import '@/assets/styles/global.css'
import '@/assets/styles/positions.css'

const piniaPlugin = createPinia()
const app = createApp(App)

axios.defaults.baseURL = 'https://astromap.app/api/v1.0/'
app.config.globalProperties.$axios = axios

app.use(router)
app.use(piniaPlugin)

app.mount('#app')