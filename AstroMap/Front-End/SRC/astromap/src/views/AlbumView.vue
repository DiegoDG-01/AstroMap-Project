<script setup lang="ts">
import NavBar from "@/components/Global/NavBar.vue";
import FooterBar from "@/components/Global/FooterBar.vue";

import AlbumCard from "@/components/Information/AlbumCard.vue";

import axios from "axios";

import {ref, onBeforeMount} from "vue";

const album = ref([]);

onBeforeMount(() => {
  axios
      .get("skymaps/")
      .then((response) => {
        response.data.forEach((item) => {
          item.date = new Date(item.date).toLocaleString();
        });
        album.value = response.data;
      })
      .catch((error) => {
        console.log(error);
      });
});

const handleImageDeleted = (map_uid: string) => {
  album.value = album.value.filter((item) => item.map_uid !== map_uid);
}

</script>

<template>
  <NavBar/>

  <div class="bg-dark py-vh-2">
    <div class="container ">
      <div class="row">
        <div class="col-12 col-md-6 col-lg-6" v-for="(item, index) in album" :key="index">
          <AlbumCard
              v-if="item.status_code === 'completed'"
              :ID="item.map_uid"
              :Location="item.location"
              :Visualization="item.visualization_date"
              :Creation="item.date"
              :Url="item.url"
              @imageDeleted="handleImageDeleted"
          />
          <AlbumCard
              v-else-if="item.status_code === 'in_progress'"
              :Location="item.location"
              :Visualization="item.visualization_date"
              :Creation="item.date"
              :status="true"
              Message="La imagen se esta procesando, por favor espera 👩🏼‍🚀"
          />
          <AlbumCard
              v-else-if="item.status_code === 'error'"
              :ID="item.map_uid"
              :Location="item.location"
              :Visualization="item.visualization_date"
              :Creation="item.date"
              :status="false"
              Message="Ha ocurrido un error 🥲"
              @imageDeleted="handleImageDeleted"
          />
        </div>
      </div>
    </div>
  </div>

  <FooterBar/>
</template>

<style scoped>

</style>