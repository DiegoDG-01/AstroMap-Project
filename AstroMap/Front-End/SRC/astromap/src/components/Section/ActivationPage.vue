<script setup lang="ts">
import NavigationButton from "@/components/Global/NavigationButton.vue";

import axios from "axios";
import {useRouter} from "vue-router";
import {onBeforeMount, ref} from "vue";

const router = useRouter();
const result = ref(null);
const uid = router.currentRoute.value.params.uid;
const token = router.currentRoute.value.params.token;

onBeforeMount(() => {
  axios
      .post("/auth/users/activation/", {
        uid: uid,
        token: token,
      })
      .then((response) => {
        if (response.status === 204) {
          result.value = true;
        }
        else {
          result.value = false;
        }
      })
      .catch((error) => {
        result.value = false;
      });
});
</script>

<template>
  <div v-if="result === true ">
    <h1 class="fw-bolder mb-4">Verificación de correo confirmada</h1>
    <p class="lead mb-4">Tu correo ha sido verificado con éxito, ahora puedes iniciar sesión en la plataforma.</p>
    <NavigationButton to="/auth/login" text="Iniciar sesión"/>
  </div>
  <div v-else>
    <h1 class="fw-bolder mb-4">Error al verificar correo</h1>
    <p class="lead mb-4">Hubo un error al verificar tu correo, por favor intenta de nuevo.</p>
    <NavigationButton to="/auth/login" text="Reenviar correo"/>
  </div>
</template>

<style scoped>

</style>