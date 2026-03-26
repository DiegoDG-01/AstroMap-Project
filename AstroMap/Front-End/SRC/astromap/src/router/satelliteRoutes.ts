import { RouteRecordRaw} from "vue-router";
import SatellitesView from "@/views/SatellitesView.vue";
import SatelliteView from "@/views/SatelliteView.vue";

const satelliteRoutes: Array<RouteRecordRaw> = [
    {
        path: '/satellite/list/',
        name: 'satellites',
        component: SatellitesView
    },
    {
        path: '/satellite/list/:name',
        name: 'satellite',
        component: SatelliteView
    }
]

export default satelliteRoutes;