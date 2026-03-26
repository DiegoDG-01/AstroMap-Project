<script lang="ts" setup>
import {onBeforeMount, onMounted, ref} from "vue";
import { useAuthStore } from "./store/auth";
import axios from "axios";

const authStore = useAuthStore();

onBeforeMount(() => {
  authStore.initializeStore();
  const sessionExists = ref(authStore.access);

  if (sessionExists.value) {
    axios.defaults.headers.common["Authorization"] = `JWT ${sessionExists.value}`;
  } else {
    axios.defaults.headers.common["Authorization"] = '';
  }
});

onMounted(() => {
  setInterval(refreshToken, 1000 * 60 * 60);
});

const refreshToken = () => {
  const access_token = {
    refresh: authStore.refresh
  }

  axios.post('auth/jwt/refresh/', access_token)
      .then(response => {
        authStore.setAccess(response.data.access);
        localStorage.setItem('access_token', response.data.access);

        axios.defaults.headers.common["Authorization"] = `JWT ${response.data.access}`;
      })
      .catch(error => {
        authStore.setAccess("");
        authStore.setRefresh("");
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
      });
}


</script>

<template>
  <router-view />
</template>

<style>
body {
  background-color: black !important;
}
</style>
