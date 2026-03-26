import { RouteRecordRaw } from "vue-router";
import SkymapView from "@/views/SkymapView.vue";
import AlbumView from "@/views/AlbumView.vue";

const skymapRoutes: Array<RouteRecordRaw> = [
    {
        path: "/skymap",
        name: "skymap",
        component: SkymapView,
        meta: {
            requiresAuth: true,
        }
    },
    {
        path: "/skymap/album/",
        name: "album",
        component: AlbumView,
        meta: {
            requiresAuth: true,
        }
    },
];

export default skymapRoutes;
