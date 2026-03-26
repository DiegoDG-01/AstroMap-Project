<script lang="ts">
import {defineComponent} from "vue";

export default defineComponent({
  name: "SplitterInfo",
  props: {
    title: {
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
  <h2 class="display-4 fw-bold">{{ title }}</h2>
  <p class="lead border-top pt-5 mt-5">{{ info }}</p>
</template>

<style scoped>

</style>