<script lang="ts">
import { defineComponent } from "vue";

export default defineComponent({
  name: "ButtonForm",
  props: {
    text: {
      type: String,
      required: true,
    },
    extraClass: {
      type: String,
      required: false,
      default: "",
    },
  }
});
</script>

<template>
  <button
      :class="extraClass"
      type="submit"
      class="button btn btn-white btn-outline-light bg-white text-black rounded-5"
  >{{ text }}</button>
</template>

<style scoped>

.btn-xl {
  --bs-btn-padding-y: calc(.75rem + .5vh);
  --bs-btn-padding-x: calc(2rem + 2vw);
  --bs-btn-font-size: 1.2rem;
  --bs-btn-border-radius: 99rem;
}

.button:hover {
  background-color: #000 !important;
  color: #fff !important;
}

</style>