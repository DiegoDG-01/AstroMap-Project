import { RouteRecordRaw } from 'vue-router'

import FaqView from "@/views/FaqView.vue";
import HomeView from '../views/HomeView.vue';
import AboutView from '../views/AboutView.vue';

const homeRoutes: Array<RouteRecordRaw> = [
    {
        path: '/',
        name: 'home',
        component: HomeView
    },
    {
        path: '/about',
        name: 'about',
        component: AboutView
    },
    {
        path: '/faq',
        name: 'faq',
        component: FaqView
    }
]

export default homeRoutes;