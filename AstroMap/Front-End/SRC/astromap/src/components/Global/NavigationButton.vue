<script lang="ts">
import { defineComponent } from "vue";

export default defineComponent({
  name: "NavigationButton",
  props: {
    text: {
      type: String,
      required: true,
    },
    to: {
      type: String,
      required: true,
    },
  }
});
</script>

<template>
  <router-link
      :to="to"
      type="button"
      class="button btn btn-outline-light m-1 rounded-5 text-white bg-transparent"
  >{{ text }}</router-link>
</template>

<style scoped>

.button:hover {
  background-color: #ffffff !important;
  color: #000000 !important;
}

</style>