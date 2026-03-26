<script lang="ts">
import axios from "axios";
import InputForm from "@/components/Global/InputForm.vue";
import ButtonForm from "@/components/Global/ButtonForm.vue";

import Toast from 'bootstrap/js/dist/toast';
import ToastComp from "@/components/Global/ToastComp.vue";


import {ref} from "vue";
import {useRouter} from "vue-router";

export default {
  name: "RegisterForm",
  components: {
    InputForm,
    ButtonForm,
    ToastComp
  },
  setup() {
    const router = useRouter();
    const email = ref("");
    const username = ref("");
    const password = ref("");
    const password_confirm = ref("");
    const isLoading = ref(false);


    let typeToast = ref('');
    let titleToast = ref('');
    let contentToast = ref('');

    const showToast = () => {
      const toastElList = [].slice.call(document.querySelectorAll('.toast'))
      const toastList = toastElList.map(function (toastEl) {
        return new Toast(toastEl)
      });
      toastList.forEach(toast => toast.show());
    }

    const submitForm = async () => {

      isLoading.value = true; // Iniciar la carga

      const FormData = {
        email: email.value,
        username: username.value,
        password: password.value,
        re_password: password_confirm.value,
      };

      try {
        const response = await axios.post('auth/users/', FormData);

        if(response.status === 201) {
          titleToast.value = 'Registro completado';
          contentToast.value = 'Se ha enviado un correo de confirmación a tu dirección de correo';
          typeToast.value = 'success';
          showToast();
          router.push('/auth/pending/activation');
        }
      } catch (e: any) {

        if(e.code === 'ERR_NETWORK') {
          titleToast.value = 'Error de conexión';
          contentToast.value = 'No se ha podido establecer conexión con el servidor';
          typeToast.value = 'error';
        } else {

          let keys: string = Object.keys(e.response.data)[0];

          if(e.response.status != 200) {
            contentToast.value = '';
            titleToast.value = 'Datos incorrectos';
            typeToast.value = 'warning';

            e.response.data[keys].forEach((error: string) => {
              contentToast.value += error + '\n';
            });
          }
        }
        showToast();
      } finally {
        isLoading.value = false; // Finalizar la carga
      }
    }
    return {
      email,
      username,
      password,
      password_confirm,
      isLoading,
      submitForm,
      typeToast,
      titleToast,
      contentToast
    }
  }
}
</script>

<template>
  <ToastComp :title="titleToast" :content="contentToast" :type="typeToast"/>
  <h1>Crea tu cuenta</h1>

  <form class="row" @submit.prevent="submitForm">
    <div class="col-12">
      <div class="mb-3">
        <div class="mb-3">
          <InputForm v-model="username"
                      id="username" name="username" type="text" label="Nombre de usuario" is_required/>
        </div>

        <div class="mb-3">
          <InputForm v-model="email"
                      id="email" name="email" type="email" label="Correo" is_required />
        </div>

        <div class="mb-3">
          <InputForm v-model="password"
                      id="password" name="password" type="password" label="Contraseña" is_required />
        </div>

        <div class="mb-3">
          <InputForm v-model="password_confirm"
                      id="password_confirm" name="password_confirm" type="password" label="Confirmar contraseña" is_required />
        </div>
      </div>
      <ButtonForm text="Registrarse" extra-class="btn-xl mb-4 me-2" @submit="submitForm"/>
      <div v-if="isLoading" class="spinner-border" role="status"></div>
    </div>
  </form>
  <div class="col-12">
    <router-link to="/auth/login" class="text-white">¿Ya tienes cuenta? Inicia sesión</router-link>
  </div>
</template>

<style scoped>
</style>