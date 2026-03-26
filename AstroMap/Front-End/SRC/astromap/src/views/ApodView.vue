<script setup lang="ts">
import axios from "axios";
import NavBar from "@/components/Global/NavBar.vue";
import ServiceUnavailable from "@/assets/info/service_unavailable.jpg";
import FooterBar from "@/components/Global/FooterBar.vue";
import SplitterInfo from "@/components/Information/SplitterInfo.vue";
import { onBeforeMount, ref } from "vue";

let loading = ref(true);
let response = ref({
  title: "",
  explanation: "",
  url: "",
});

onBeforeMount(async () => {
  try {
    const request = await axios.get('nasa/apod/', {
      headers: {
        "accept": "application/json",
        "Content-Type": "application/json",
      },
    });

    if (request.status !== 200) {
      throw new Error("HTTP error, status = " + request.status);
    }

    response.value = request.data;

  } catch (error) {
    response.value = {
      title: "🚀 ¡Exploración en pausa! 🌌",
      explanation: "Lo sentimos, pero nuestro servicio está temporalmente fuera de órbita. Estamos trabajando arduamente para retomar la ruta planificada y volver a estar en línea pronto. Agradecemos tu paciencia y comprensión.",
    };
  } finally {
    loading.value = false;
  }
});
</script>

<template>
  <div>
    <NavBar/>

    <div v-if="!loading" class="row d-flex justify-content-center py-vh-3 pb-0 text-white">
      <div class="col-12 col-lg-10 col-xl-8">
        <div class="row">
          <div class="col-12">
            <SplitterInfo :title="response.title" :info="response.explanation"/>
          </div>
        </div>
      </div>
      <div class="row">
        <div class="d-flex justify-content-center col-12 py-vh-2">
          <img
              v-if="response.url"
              :src="response.url"
              alt=""
              width="723" height="491"
              class="img-fluid position-relative rounded-5 shadow"
          />
          <img
              v-else
              :src="ServiceUnavailable"
              alt=""
              width="500" height="500"
              class="img-fluid position-relative rounded-5 shadow"
          />
        </div>
      </div>
      <FooterBar/>
    </div>
  </div>
</template>

<style scoped>
/* Estilos adicionales según sea necesario */
</style>
