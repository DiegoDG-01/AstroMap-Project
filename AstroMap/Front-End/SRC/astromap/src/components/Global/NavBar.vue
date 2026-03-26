<script setup lang="ts">
import {onBeforeMount, ref, Ref, computed} from "vue";

import Toast from "bootstrap/js/dist/toast";
import ToastComp from "@/components/Global/ToastComp.vue";

import { useAuthStore } from "@/store/auth";

import Logo from "@/assets/logo.png";
import NavigationButton from "@/components/Global/NavigationButton.vue";

let isAuth: Ref<boolean> = ref(false);

const titleToast = 'Sesión cerrada';
const toastContent = 'Vuelve pronto 🧑🏼‍🚀👩🏼‍🚀';
const toastType = 'success';

const showToast = () => {
  const toastElList = [].slice.call(document.querySelectorAll('.toast'))
  const toastList = toastElList.map(function (toastEl) {
    return new Toast(toastEl)
  });
  toastList.forEach(toast => toast.show());
}

const logout = () => {
  const store = useAuthStore();
  store.logout();
  isAuth.value = false;

  showToast()
}

onBeforeMount(() => {
  isAuth.value = computed(() => {
    return localStorage.getItem('access_token') !== null;
  })
});
</script>

<template>
  <nav class="navbar navbar-expand-lg rounded sticky-top bg-black">
    <div class="container">
      <router-link class="navbar-brand col-lg-3 me-0 fs-3 fw-bold text-white ms-2 d-flex align-items-center d-lg-none" to="/">
        <img :src="Logo" alt="logo" width="40" height="45" class="d-inline-block align-text-top">
        AstroMap
      </router-link>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbar">
        <span class="navbar-toggler-icon text-white"></span>
      </button>

      <div class="collapse navbar-collapse d-lg-flex align-items-center" id="navbar">
        <router-link class="navbar-brand col-lg-3 me-0 fs-3 fw-bold text-white ms-2 d-flex align-items-center d-none d-lg-block" to="/">
          <img :src="Logo" alt="logo" width="40" height="45" class="d-inline-block align-text-top">
          AstroMap
        </router-link>

        <ul class="navbar-nav col-lg-6 justify-content-lg-center">
          <li class="nav-item">
            <router-link to="/apod" class="nav-link px-2 text-white fs-5">Foto del día</router-link>
          </li>
          <li class="nav-item">
            <router-link to="/satellite/list" class="nav-link px-2 text-white fs-5">Satélites</router-link>
          </li>
          <li class="nav-item">
            <router-link to="/skymap" class="nav-link px-2 text-white fs-5">Crear mapa</router-link>
          </li>
          <li class="nav-item" v-if="isAuth.value">
            <router-link to="/skymap/album" class="nav-link px-2 text-white fs-5">Álbum</router-link>
          </li>
        </ul>

        <div class="d-lg-flex col-lg-3 justify-content-lg-end" v-if="!isAuth.value">
          <NavigationButton text="Iniciar Sesión" to="/auth/login"/>
          <NavigationButton text="Registrarse" to="/auth/register"/>
        </div>
        <div class="d-lg-flex col-lg-3 justify-content-lg-end" v-else>
          <NavigationButton text="Cerrar Sesión" to="/" @click="logout" />
        </div>
      </div>
    </div>
  </nav>

  <ToastComp :title="titleToast" :content="toastContent" :type="toastType"/>
</template>

<style scoped>
.nav-link:hover {
  border-bottom: 1px solid white;
  font-size: 1.5rem;
}

.navbar-toggler-icon {
  background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 30 30'%3e%3cpath stroke='rgba(255, 255, 255, 1)' stroke-linecap='round' stroke-miterlimit='10' stroke-width='2' d='M4 7h22M4 15h22M4 23h22'/%3e%3c/svg%3e");
}
</style>