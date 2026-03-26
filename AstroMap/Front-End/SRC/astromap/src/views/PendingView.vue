<script setup lang="ts">
import Logo from "@/assets/logo.png";
import NavigationButton from "@/components/Global/NavigationButton.vue";
</script>

<template>
  <div class="h-100 container-fluid text-white">
    <div class="h-100 row d-flex align-items-stretch">

      <div class="col-12 col-md-7 col-lg-6 col-xl-5 d-flex align-items-start flex-column px-vw-5">

        <header class="mb-auto py-vh-2 col-12">
          <a class="navbar-brand pe-md-4 fs-4 col-12 col-md-auto text-center" href="/">
            <img :src="Logo" width="40px" height="40px" alt="AstroMap">
            <span class="ms-md-1 mt-1 fw-bolder me-md-5">AstroMap</span>
          </a>

        </header>
        <main class="mb-auto col-12">
          <h1 class="fw-bolder mb-4">Verificación de correo</h1>
          <p class="mb-4">Gracias por registrarte en AstroMap. Hemos enviado un mensaje con un enlace de verificación a tu dirección de correo electrónico. </p>
          <NavigationButton to="/" text="Ir al inicio" />
        </main>
      </div>

      <div class="col-12 col-md-5 col-lg-6 col-xl-7 gradient"></div>
    </div>
  </div>
</template>

<style scoped>

</style>