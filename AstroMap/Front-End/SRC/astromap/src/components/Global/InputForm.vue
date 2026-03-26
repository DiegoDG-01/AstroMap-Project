<script setup lang="ts">
import { defineProps, defineEmits } from 'vue'

const props = defineProps({
  id: {
    type: String,
    required: true
  },
  name: {
    type: String,
    required: true
  },
  type: {
    type: String,
    required: true
  },
  label: {
    type: String,
    required: true
  },
  is_required: {
    type: Boolean,
    default: false
  },
  modelValue: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue'])

const updateValue = (event) => {
  emit('update:modelValue', event.target.value)
}

</script>

<template>
  <label :for="id" class="form-label">{{ label }}</label>
  <input :id="id" :name="name" :type="type" class="form-control form-control-lg bg-gray-800 border-dark"
      :required="is_required" :value="modelValue" @input="updateValue" />
</template>

<style scoped>

</style>