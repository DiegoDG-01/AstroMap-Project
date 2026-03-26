import {createRouter, createWebHistory, RouteRecordRaw} from 'vue-router'

import homeRoutes from "@/router/homeRoutes";
import nasaRoutes from "@/router/nasaRoutes";
import authRoutes from "@/router/authRoutes";
import skymapRoutes from "@/router/skymapRoutes";
import satelliteRoutes from "@/router/satelliteRoutes";

const routes: Array<RouteRecordRaw> = [
    ...homeRoutes,
    ...satelliteRoutes,
    ...nasaRoutes,
    ...authRoutes,
    ...skymapRoutes
]

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes
})

router.beforeEach((to, from, next)=>{
    if(to.matched.some(record => record.meta.requiresAuth)){
        if(localStorage.getItem('access_token') == null){
            next({
                path: '/auth/login',
                params: {nextUrl: to.fullPath}
            })
        }
    }

    next()
});

export default router
