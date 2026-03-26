<script lang="ts">
import {defineComponent} from "vue";

export default defineComponent({
  name: "CardInfo",
  props: {
    isHTML: {
      type: Boolean,
      default: false
    },
    title:{
      type: String,
      required: true
    },
    info: {
      type: String,
      required: true
    }
  }
})

</script>

<template>
  <div class="row d-flex align-items-start" >
    <div class="col-12 col-lg-12">
      <h2 class="h3 mt-5 border-top pt-5">{{ title }}</h2>
      <p class="text-secondary" v-if="isHTML" v-html="info"></p>
      <p class="text-secondary" v-else>{{ info }}</p>
    </div>
  </div>
</template>

<style scoped>

</style>