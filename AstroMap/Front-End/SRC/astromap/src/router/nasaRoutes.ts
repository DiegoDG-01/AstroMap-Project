import { RouteRecordRaw} from "vue-router";
import ApodView from "@/views/ApodView.vue";

const apodRoutes: Array<RouteRecordRaw> = [
    {
        path: '/apod',
        name: 'apod',
        component: ApodView
    },
]

export default apodRoutes;