<script setup lang="ts">
import { defineProps } from "vue";
import CubeSat from "@/assets/satellite/cubesat.webp";

const props = defineProps({
  satelliteName: {
    type: String,
    required: true,
  },
});
</script>

<template>
  <div class="card bg-transparent mb-5 text-white">
    <div class="bg-dark shadow rounded-5 p-0">
      <img :src="CubeSat" width="582" height="327" alt="satellite image" class="img-fluid rounded-5 no-bottom-radius">
      <div class="p-5">
        <h2 class="fw-lighter">{{ satelliteName }}</h2>
        <a :href="'/satellite/list/' + satelliteName + '/'" class="link-fancy link-fancy-light">Seguir satélite</a>
      </div>
    </div>
  </div>
</template>

<style scoped>

</style>