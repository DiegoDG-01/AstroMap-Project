<script setup lang="ts">
import { computed } from 'vue';
import { useRouter } from 'vue-router';

import Logo from "@/assets/logo.png";

import LoginForm from "@/components/Forms/LoginForm.vue";
import RegisterForm from "@/components/Forms/RegisterForm.vue";

import RecoverForm from "@/components/Forms/Password/RecoverForm.vue";
import ActivationPage from "@/components/Section/ActivationPage.vue";
import ResetForm from "@/components/Forms/Password/ResetForm.vue";
import InfoPage from "@/components/Section/InfoPage.vue";

const router = useRouter();

const isActivationRoute = computed(() => {
  return router.currentRoute.value.path.startsWith('/auth/activate/');
});

const isResetConfirmRoute = computed(() => {
  return router.currentRoute.value.path.startsWith('/auth/password/reset/confirm/');
});
</script>

<template>

  <div class="h-100 container-fluid text-white">
    <div class="h-100 row align-items-stretch">
      <div class="col-12 col-md-7 col-lg-6 col-xl-5 d-flex align-items-start flex-column px-vw-5">
        <header class="mb-auto py-vh-2 col-12">
          <router-link to="/" class="navbar-brand pe-md-4 fs-4 col-12 col-md-auto text-center d-flex align-items-center">
            <img :src=Logo alt="logo" width="40" height="45" class="d-inline-block align-text-top">
            <span class="ms-md-1 mt-1 fw-bolder me-md-5">AstroMap</span>
          </router-link>
        </header>
        <main class="mb-auto col-12">
          <!--    Login and Register views      -->
          <LoginForm v-if="$route.path === '/auth/login'" />
          <RegisterForm v-else-if="$route.path === '/auth/register'" />

          <!--    Info views      -->
          <InfoPage v-else-if="$route.path === '/auth/pending/activation'"
                    title="Verificación de correo pendiente"
                    message="Tu cuenta ha sido creada con éxito, pero necesitas verificar tu correo para poder iniciar sesión."
                    buttonText="Iniciar sesión"
                    buttonLink="/auth/login" />


          <!--    Activation view for new accounts      -->
          <ActivationPage v-else-if="isActivationRoute" />

          <!--    Password views      -->
          <RecoverForm v-if="$route.path === '/auth/password/reset'" />
          <InfoPage v-else-if="$route.path === '/auth/password/reset/pending'"
                    title="Restauración de contraseña"
                    message="Te hemos enviado un correo con las instrucciones para restaurar tu contraseña. Por favor revisa tu bandeja de entrada y sigue las instrucciones."
                    buttonText="Iniciar sesión"
                    buttonLink="/auth/login" />
          <ResetForm v-else-if="isResetConfirmRoute" />
        </main>
      </div>
      <div class="col-12 col-md-5 col-lg-6 col-xl-7 gradient">
      </div>
    </div>
  </div>

</template>

<style>

html, body, #app{
  height: 100% !important;
  width: 100% !important;
}

</style>