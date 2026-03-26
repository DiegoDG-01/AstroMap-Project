<script setup lang="ts">
import axios from "axios";
import { useRouter } from "vue-router";

import {ref, onBeforeMount } from "vue";

import NavBar from "@/components/Global/NavBar.vue";
import FooterBar from "@/components/Global/FooterBar.vue";

// import CesiumMap from "@/components/CesiumMap.vue";
import SplitterInfo from "@/components/Information/SplitterInfo.vue";
import CesiumMap from "@/components/Section/SatelliteMap.vue";

let TLE = null;
const router = useRouter();
const data = ref('');
const SatName = router.currentRoute.value.params.name;

onBeforeMount(() => {

  axios.get(`satellites/${SatName}/`)
      .then((response) => {
        TLE = [response.data.tle_line_1, response.data.tle_line_2]
        localStorage.setItem(`TLE-${SatName}`, JSON.stringify([TLE[0], TLE[1]]));
        data.value = response.data;
      })
      .catch((error) => {
        console.log(error);
      });
});
</script>

<template>

  <NavBar/>

  <div class="row d-flex justify-content-center py-vh-3 pb-0 text-white">
    <div class="col-12 col-lg-10 col-xl-8">
      <div class="row">
        <div class="col-12">
          <SplitterInfo v-if="data" :title="data.name" :info="data.info"/>
          <CesiumMap v-if="data" class="mb-5" :satelliteName="SatName"/>
        </div>
      </div>
    </div>
  </div>

  <FooterBar/>
</template>

<style scoped>

</style>