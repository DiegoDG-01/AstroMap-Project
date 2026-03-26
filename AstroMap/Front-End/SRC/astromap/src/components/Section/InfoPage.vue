<script setup lang="ts">
import {defineProps} from "vue";

import NavigationButton from "@/components/Global/NavigationButton.vue";

const props = defineProps({
  title: String,
  message: String,
  buttonText: String,
  buttonLink: String
});
</script>

<template>
  <h1 class="fw-bolder mb-4">{{ title }}</h1>
  <p class="lead mb-4">{{ message }}</p>
  <NavigationButton :to="buttonLink" :text="buttonText"/>
</template>

<style scoped>

</style>