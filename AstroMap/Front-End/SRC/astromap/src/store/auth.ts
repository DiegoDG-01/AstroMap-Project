import {defineStore} from "pinia";

export const useAuthStore = defineStore({
    id: 'auth',
    state: () => ({
        access: "",
        refresh: "",
    }),
    getters: {
        isAuthenticated: () => localStorage.getItem('access_token') !== null,
        getAccess: (state) => state.access,
        getRefresh: (state => state.refresh),
    },
    actions: {
        initializeStore() {
            if (localStorage.getItem('access_token')) {
                this.access = localStorage.getItem('access_token') as string
                this.refresh = localStorage.getItem('refresh_token') as string
            } else {
                this.access = "";
                this.refresh = "";
            }
        },
        setAccess(access: string) {
            this.access = access
        },
        setRefresh(refresh: string) {
            this.refresh = refresh
        },
        logout() {
            this.access = ""
            this.refresh = ""
            localStorage.removeItem('access_token')
            localStorage.removeItem('refresh_token')
        }
    }
});