<script lang="ts">
import {ref, watch} from "vue";

export default {
  name: 'ToastComp',
  props:{
    title: {
      type: String,
      required: true
    },
    content: {
      type: String,
      required: true
    },
    type: {
      type: String,
      required: true
    }
  },
  setup(props: any) {

    let typeToast = ref('');

    watch(() => props.type, (newValue) => {
      if(newValue === 'success') {
        typeToast.value = 'bg-success text-white'
      } else if(newValue === 'error') {
        typeToast.value = 'bg-danger text-white'
      } else if(newValue === 'warning') {
        typeToast.value = 'bg-warning text-dark'
      } else if(newValue === 'info') {
        typeToast.value = 'bg-info text-white'
      } else {
        typeToast.value = 'bg-success text-white'
      }
    }, { immediate: true })

    return {
      typeToast
    }
  }
}
</script>

<template>

  <div class="toast" role="alert" aria-live="assertive" aria-atomic="true" :class="typeToast">
    <div class="toast-header">
<!--      <img src="" class="rounded me-2" alt="...">-->
      <strong class="me-auto">{{ title }}</strong>
      <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
    </div>
    <div class="toast-body" >
      {{ content }}
    </div>
  </div>
</template>

<style scoped>
.toast {
  position: absolute;
  top: 24px;
  right: 24px;
  z-index: 9999;
}
</style>
