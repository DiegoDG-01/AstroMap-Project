import { RouteRecordRaw} from "vue-router";
import AuthView from "@/views/AuthView.vue";

const authRoutes: Array<RouteRecordRaw> = [
    {
        path: '/auth/login',
        name: 'login',
        component: AuthView
    },
    {
        path: '/auth/register',
        name: 'register',
        component: AuthView
    },
    {
        path: '/auth/pending/activation',
        name: 'pending-activation',
        component: AuthView
    },
    {
        path: '/auth/activate/:uid/:token',
        name: 'activation',
        component: AuthView,
    },
    {
        path: '/auth/password/reset',
        name: 'password-reset',
        component: AuthView
    },
    {
        path: '/auth/password/reset/pending',
        name: 'password-reset-pending',
        component: AuthView
    },
    {
        path: '/auth/password/reset/confirm/:uid/:token',
        name: 'password-reset-confirm',
        component: AuthView
    }
]

export default authRoutes;