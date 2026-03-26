<script setup lang="ts">
import InputForm from "@/components/Global/InputForm.vue";
import ButtonForm from "@/components/Global/ButtonForm.vue";

import { ref } from "vue";
import axios from "axios";
import { useRouter } from "vue-router";

const router = useRouter();

const password = ref("");
const password_confirm = ref("");
const uid = router.currentRoute.value.params.uid;
const token = router.currentRoute.value.params.token;

const submitForm = () => {
  axios
    .post("/auth/users/reset_password_confirm/", {
      uid: uid,
      token: token,
      new_password: password.value,
      re_new_password: password_confirm.value,
    })
    .then((response) => {
      console.log(response);
      router.push({ path: "/auth/login" });
    })
    .catch((error) => {
      console.log(error);
    });
};

</script>

<template>
  <h1>Cambiar contraseña</h1>

  <form class="row" method="POST" @submit.prevent="submitForm">
    <div class="col-12">
      <div class="mb-3">
        <InputForm id="password" name="password" type="password" label="Contraseña" v-model="password" is_required />
      </div>
      <div class="mb-3">
        <InputForm id="password_confirm" name="password_confirm" type="password" label="Confirmar contraseña" v-model="password_confirm" is_required />
      </div>
      <ButtonForm text="Cambiar contraseña" extra-class=" mb-4" @submit="submitForm" />
    </div>
  </form>
</template>

<style scoped>

</style>