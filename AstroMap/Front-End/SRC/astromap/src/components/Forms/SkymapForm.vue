<script setup lang="ts">
import {watch, ref, onMounted} from "vue";

import axios from "axios";

// Functions for map
// >>> Get position from map
import {locationMap, markerPosition, throttleMapClick} from "@/functions/LeafletMap";
import {LMap, LMarker, LTileLayer} from "@vue-leaflet/vue-leaflet";
import {setDateTime, setLocation} from "@/functions/PreviewMap";
import ButtonForm from "@/components/Global/ButtonForm.vue";

import SkymapDesign from "@/components/Section/SkymapDesign.vue";

import {getConfig} from "@/functions/PreviewMap";

// Variables for map
const zoom = 5;
const positionDefault = [19.4326, -99.1332];

// Variables of the form
const dateForm = ref('');
const timeForm = ref('');
const showDesignTab = ref(false);

const submitForm = () => {
  // Prepare config data to send
  const skymapConfig = getConfig();
  skymapConfig.Location = locationMap.value;
  skymapConfig.Date = dateForm.value;
  skymapConfig.Time = timeForm.value;

  // serialize data
  const data = JSON.stringify(skymapConfig);

  axios.post('skymaps/', data, {
    headers: {
      'Content-Type': 'application/json'
    }
  })
  .then((response) => {
    console.log(response);
  })
  .catch((error) => {
    console.log(error);
  });
}


onMounted(() => {
  // Observa los cambios en locationForm y dateForm
  watch(dateForm, () => {
    // Aquí puedes llamar a setText con los valores que necesites
    if (dateForm.value && timeForm.value) {
      const newVal = `${dateForm.value} ${timeForm.value}`;
      setDateTime(newVal);
    }
  });

  watch(timeForm, () => {
    // Aquí puedes llamar a setText con los valores que necesites
    if (dateForm.value && timeForm.value) {
      const newVal = `${dateForm.value} ${timeForm.value}`;
      setDateTime(newVal);
    }
  });

  watch(locationMap, (newVal) => {
    // Aquí puedes llamar a setText con los valores que necesites
    setLocation(newVal);
  });
})

</script>

<template>
  <form class="mt-3" @submit.prevent="submitForm">
    <div v-if="!showDesignTab">
      <div class="form-group">
        <label for="id_Time">Hora</label>
        <input type="time" name="Time" class="form-control form-control-sm bg-gray-800 border-dark"
               v-model="timeForm" required>

        <label for="id_Date">Fecha</label>
        <input type="date" name="Date" class="form-control form-control-sm bg-gray-800 border-dark"
               v-model="dateForm" required>

        <label for="id_Location">Ubicación</label>
        <input type="text" name="Location" readonly
               class="form-control form-control-sm bg-gray-800 border-dark" placeholder="Ciudad, Estado, País"
               v-model="locationMap" required>
      </div>

      <div class="mt-3" style="height:400px">
        <l-map :zoom="zoom" :center="positionDefault" :use-global-leaflet="false" @click="throttleMapClick">
          <l-tile-layer
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
              layer-type="base"
              name="OpenStreetMap"
          ></l-tile-layer>
          <l-marker v-if="markerPosition" :lat-lng="markerPosition"></l-marker>
        </l-map>
      </div>
    </div>

    <div v-else>
      <SkymapDesign />
    </div>

    <div class="d-flex justify-content-evenly mt-2" v-if="!showDesignTab">
      <ButtonForm text="Crear mapa" />
      <button type="button" class="btn btn-outline-light rounded-5" @click="showDesignTab = true">
        Diseña tu mapa
      </button>
    </div>

    <div class="d-flex justify-content-evenly mt-2" v-else>
      <button type="button" class="btn btn-outline-light rounded-5" @click="showDesignTab = false">
        Regresar
      </button>
    </div>

  </form>
</template>

<style scoped>

</style>