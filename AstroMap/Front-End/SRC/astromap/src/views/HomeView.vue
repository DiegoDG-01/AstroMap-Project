<script setup lang="ts">
import NavBar from "@/components/Global/NavBar.vue";
import FooterBar from "@/components/Global/FooterBar.vue";

import image3 from "@/assets/home/Index1.jpg";
import image from "@/assets/home/Index2.jpg";
import image2 from "@/assets/home/Index3.jpg";

// import
</script>

<template>

  <NavBar/>

  <main>
    <!--  First section welcome -->
    <div class="w-100 overflow-hidden position-relative text-white">
      <div class="position-absolute w-100 h-100 opacity-75 top-0 start-0"></div>
      <div class="container py-vh-3 px-vw-5 position-relative mt-5 text-center">
        <div class="row d-flex align-items-center justify-content-center py-5">
          <div class="col-12 col-xl-10">
            <h1 class="display-1 fw-bold">Un viaje a través del universo</h1>
          </div>
          <div class="col-12 col-xl-8">
            <p class="lead fs-4">¡Bienvenidos al maravilloso mundo de la astronomía! Sumérgete en la belleza y los
              misterios del universo en el que habitamos.</p>
          </div>
        </div>
      </div>
    </div>
    <!-- Separator with images -->
    <div class="w-100 position-relative text-white bg-cover d-flex align-items-center">
      <div class="container-fluid px-5">
        <div class="row d-flex align-items-center position-relative justify-content-center px-0 g-5">
          <div class="col-12 col-lg-6">
            <img :src="image" alt="image" class="img-fluid rounded-5">
          </div>
          <div class="col-12 col-lg-3">
            <img :src="image2" alt="image" class="img-fluid rounded-5">
          </div>
          <div class="col-12 col-lg-3">
            <img :src="image3" alt="image" class="img-fluid rounded-5">
          </div>
        </div>
      </div>
    </div>
    <!--  Second section gray color -->
    <div class="">
      <div class="container px-vw-5 py-vh-5 text-white">
        <div class="row d-flex align-items-center">
          <div class="col-12 col-lg-7 text-lg-end">
            <span class="h3 text-secondary fw-lighter">Lo que hacemos</span>
            <h2 class="display-4 fw-bold">
              Nuestro objetivo es despertar el interés y la curiosidad en nuevas personas brindando una
              experiencia única y cautivadora mientras exploran las maravillas del universo.
            </h2>
          </div>
          <div class="col-12 col-lg-5">
            <h3 class="pt-5">Trabajamos para crear algo único</h3>
            <p class="text-secondary">
              Aún estamos en una fase temprana de desarrollo, es posible que encuentres algunos errores o problemas en
              el
              sitio web. Por lo que te pedimos paciencia mientras trabajamos en solucionar cualquier problema que surja.
              <br>
              <a href="#" class="link-fancy link-fancy-light me-2">Mas informacion</a>
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="currentColor"
                   class="bi bi-arrow-right-circle" viewBox="0 0 16 16">
                <path fill-rule="evenodd"
                      d="M1 8a7 7 0 1 0 14 0A7 7 0 0 0 1 8zm15 0A8 8 0 1 1 0 8a8 8 0 0 1 16 0zM4.5 7.5a.5.5 0 0 0 0 1h5.793l-2.147 2.146a.5.5 0 0 0 .708.708l3-3a.5.5 0 0 0 0-.708l-3-3a.5.5 0 1 0-.708.708L10.293 7.5H4.5z"></path>
              </svg>
            </p>
            <h3 class="border-top border-secondary pt-5 mt-5">Explora el universo con nosotros</h3>
            <p class="text-secondary">
              Gracias por visitar nuestro sitio y ser parte de nuestra comunidad. Estamos emocionados de compartir
              nuestro
              proyecto contigo y esperamos que disfrutes de la experiencia de crear tu propio mapa.
              <br>
              <a href="#" class="link-fancy link-fancy-light me-2">Mas informacion</a>
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" fill="currentColor"
                   class="bi bi-arrow-right-circle" viewBox="0 0 16 16">
                <path fill-rule="evenodd"
                      d="M1 8a7 7 0 1 0 14 0A7 7 0 0 0 1 8zm15 0A8 8 0 1 1 0 8a8 8 0 0 1 16 0zM4.5 7.5a.5.5 0 0 0 0 1h5.793l-2.147 2.146a.5.5 0 0 0 .708.708l3-3a.5.5 0 0 0 0-.708l-3-3a.5.5 0 1 0-.708.708L10.293 7.5H4.5z"></path>
              </svg>
            </p>
          </div>
        </div>
      </div>
    </div>
  </main>

  <FooterBar/>
</template>

<style >

</style>