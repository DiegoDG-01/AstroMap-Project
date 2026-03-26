<script setup lang="ts">
import ButtonForm from "@/components/Global/ButtonForm.vue";
import InputForm from "@/components/Global/InputForm.vue";

import { ref } from "vue";
import axios from "axios";
import router from "@/router";

const email = ref("");
const isLoading = ref(false);

const submitForm = () => {
  isLoading.value = true;

  axios
    .post("/auth/users/reset_password/", {
      email: email.value,
    })
    .then((response) => {
      isLoading.value = false;
      router.push("/auth/password/reset/pending")
    })
    .catch((error) => {
      isLoading.value = false;
      console.log(error);
    });
};

</script>

<template>
  <h1>Recuperar contraseña</h1>
  <form class="row" method="POST" @submit.prevent="submitForm">
    <div class="col-12">
      <div class="mb-3">
        <InputForm v-model="email"
                   id="email" name="email" type="text" label="Correo electrónico" is_required />
      </div>
      <ButtonForm text="Restaurar contraseña" extra-class="mb-4 me-2" />
      <div v-if="isLoading" class="spinner-border" role="status"></div>
    </div>
  </form>
</template>

<style scoped>

</style>