<script lang="ts" setup>
// Components
import NavBar from "@/components/Global/NavBar.vue";
import Footer from "@/components/Global/FooterBar.vue";
import SkymapForm from "@/components/Forms/SkymapForm.vue";
// Vue
import {onMounted} from "vue";

// Libs
// >>> Leaflet
import "leaflet/dist/leaflet.css";

// Functions for canvas
// >>> Setup canvas and draw default options
import {setupCanvas, canvasContainer} from "@/functions/PreviewMap";

onMounted(() => {
  setupCanvas();
});

</script>

<template>

  <NavBar/>

  <div class="row d-flex justify-content-center py-vh-2 pb-0 text-white mb-5">
    <div class="col-12 col-md-10 col-xl-8 mb-5">
      <div class="row d-flex align-items-start">
        <div class="col-12 col-lg-6">
          <h2 class="h3 mt-5">Crea tu mapa estelar</h2>
          <div class="border-top"></div>
          <p class="mt-3 text-secondary">Crea un mapa estelar personalizado con la fecha y la ubicación que elijas.
            Elige entre una variedad de diseños y estilos, añade un mensaje personalizado.
          </p>

          <SkymapForm/>
        </div>
        <div class="col-12 col-lg-6 bg-gray-900 p-5 bg-dark">
          <h3 class="text-white">Vista previa</h3>
          <div class="border-top"></div>
          <div class="justify-content-center mt-2" style="width: 100%;=" ref="canvasContainer">
            <canvas id="canvas"></canvas>
          </div>
        </div>
      </div>
    </div>
  </div>

  <Footer/>

</template>

<style scoped>

</style>