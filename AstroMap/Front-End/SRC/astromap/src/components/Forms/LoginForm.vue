<script lang="ts">
import axios from "axios";
import InputForm from "@/components/Global/InputForm.vue";
import ButtonForm from "@/components/Global/ButtonForm.vue";

import Toast from 'bootstrap/js/dist/toast';
import ToastComp from "@/components/Global/ToastComp.vue";

import {ref} from "vue";
import {useRouter} from "vue-router";
import {useAuthStore} from "@/store/auth";

export default {
  name: "LoginForm",
  components: {
    ButtonForm,
    ToastComp,
    InputForm,
  },
  setup() {
    const router = useRouter();
    const store = useAuthStore();
    const username = ref("");
    const password = ref("");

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

      const FormData = {
        username: username.value,
        password: password.value,
      };

      await axios.post('auth/jwt/create/', FormData)
          .then(response => {
            store.setAccess(response.data.access)
            store.setRefresh(response.data.refresh)
            localStorage.setItem('access_token', response.data.access);
            localStorage.setItem('refresh_token', response.data.refresh);

            axios.defaults.headers.common['Authorization'] = 'JWT ' + response.data.access;
            router.push('/');
          })
          .catch(error => {
            if(error.response.status === 401) {
              titleToast.value = 'Error de autenticación';
              contentToast.value = 'Usuario o contraseña incorrectos';
              typeToast.value = 'error';
              showToast();
            }
          });
    }

    return {
      username,
      password,
      submitForm,
      typeToast,
      titleToast,
      contentToast,
    }

  }
}
</script>

<template>
  <ToastComp :title="titleToast" :content="contentToast" :type="typeToast"/>
  <h1>Iniciar Sesion</h1>

  <form class="row" @submit.prevent="submitForm">
    <div class="col-12">
      <div class="mb-3">
        <div class="mb-3">
          <InputForm v-model="username"
                      id="username" name="username" type="text" label="Nombre de usuario" is_required />
        </div>
        <div class="mb-3">
          <InputForm v-model="password"
                      id="password" name="password" type="password" label="Contraseña" is_required />
        </div>
      </div>
      <ButtonForm text="Iniciar sesión" extra-class="btn-xl mb-4" @submit="submitForm"/>
    </div>
  </form>
  <div class="col-12">
    <router-link to="/auth/password/reset" class="text-white">¿Olvidaste tu contraseña?</router-link>
  </div>
</template>

<style scoped>

</style>