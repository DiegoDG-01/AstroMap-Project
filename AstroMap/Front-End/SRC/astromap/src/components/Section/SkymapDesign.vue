<script setup lang="ts">
import {changeBase, changeCircle, changeColor} from "@/functions/PreviewMap";

</script>

<template>
  <div class="control-group">
    <h4>Color de tema:</h4>
    <div class="button-group">
      <button type="button" class="btn btn-outline-light m-2 fixed-width" @click="changeColor(false)">
        Oscuro
      </button>
      <button type="button" class="btn btn-outline-light fixed-width" @click="changeColor(true)">
        Claro
      </button>
    </div>
  </div>

  <div class="control-group text-white">
    <h4>Color de fondo:</h4>
    <div class="button-group">
      <button type="button" class="btn btn-outline-light m-2 fixed-width" @click="changeBase(false)">
        Anterior
      </button>
      <button type="button" class="btn btn-outline-light fixed-width" @click="changeBase(true)">
        Siguiente
      </button>
    </div>
  </div>

  <div class="control-group">
    <h4>Tipo de círculo:</h4>
    <div class="button-group m">
      <button type="button" class="btn btn-outline-light m-2 fixed-width" @click="changeCircle(false)">
        Anterior
      </button>
      <button type="button" class="btn btn-outline-light fixed-width" @click="changeCircle(true)">
        Siguiente
      </button>
    </div>
  </div>
</template>

<style scoped>

.control-group {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.button-group {
  display: flex;
  flex-direction: row;
  justify-content: space-between;
  align-items: center;
}

.fixed-width {
  width: 90px; /* Ajusta este valor según tus necesidades */
}

</style>