<script setup lang="ts">
import axios from "axios";
import {onBeforeMount, ref} from "vue";

import NavBar from "@/components/Global/NavBar.vue";
import FooterBar from "@/components/Global/FooterBar.vue";

import CardInfo from "@/components/Information/CardInfo.vue";

const list_sats = ref([]);
onBeforeMount(() => {
  axios.get("satellites/")
      .then((response) => {
        list_sats.value = response.data;
      })
      .catch((error) => {
        console.log(error);
      });
});
</script>

<template>
  <NavBar/>

  <div class="container text-white">
    <div class=" px-vw-5 py-vh-3">
      <div class="container px-vw-5 py-vh-3 rounded-5 shadow">
        <div class="row gx-5">
          <div v-for="sat in list_sats" :key="sat.id" class="col-12 col-md-6">
            <CardInfo :satelliteName="sat.name"/>
          </div>
        </div>
      </div>
    </div>
  </div>

  <FooterBar/>
</template>

<style scoped>

</style>