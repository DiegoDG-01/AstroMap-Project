<script setup lang="ts">
import {defineProps, defineEmits} from "vue";
import axios from "axios";

const props = defineProps({
  ID: {
    type: String,
    required: true,
  },
  Location: {
    type: String,
    required: true,
  },
  Creation: {
    type: String,
    required: true,
  },
  Visualization: {
    type: String,
    required: true,
  },
  Url: {
    type: String,
  },
  Message: {
    type: String,
  },
  status: {
    type: Boolean,
  },
})

const emit = defineEmits(["imageDeleted"]);

const downloadImage = (url: string) => {
  return fetch(url)
      .then(response => response.blob())
      .then(blob => {
        const href = window.URL.createObjectURL(blob);

        const anchorElement = document.createElement('a');

        anchorElement.href = href;
        anchorElement.download = 'skymap.png';

        document.body.appendChild(anchorElement);
        anchorElement.click();

        document.body.removeChild(anchorElement);
        window.URL.revokeObjectURL(href);
      })
      .catch(error => {
        console.log(error);
      });
}

const deleteImage = (map_uid: string) => {
  axios
      .delete(`skymaps/${map_uid}/`)
      .then((response) => {
        console.log(response);
        emit("imageDeleted", map_uid);
      })
      .catch((error) => {
        console.log(error);
      });
}

</script>

<template>
  <div class="rounded-5 bg-black p-5 shadow mb-4">
    <p class="text-secondary lead">
      Fecha y hora de la observación: {{ Visualization }}
    </p>
    <p class="text-secondary lead">
      Localización: {{ Location }}
    </p>
    <p class="text-secondary lead">
      Fecha de creación: {{ Creation }}
    </p>
    <div v-if="Url">
      <div class="d-flex justify-content-start align-items-center border-top border-secondary pt-3">
        <a class="btn btn-outline-light mr-3"
            target="_blank"
            :href="Url"
        >
          <small>Ver</small>
        </a>
        <a class="btn btn-outline-light mr-3"
            @click.prevent="downloadImage(Url)"
        >
          <small>Descargar</small>
        </a>
        <a class="btn btn-outline-light mr-3"
            @click.prevent="deleteImage(ID)"
        >
          <small>Eliminar</small>
        </a>
      </div>
    </div>
    <div v-else>
      <div class="d-flex border-top border-secondary pt-3">
        <div v-if="status" class="d-flex align-items-center">
          <small class="text-secondary lead">
            {{ Message }}
          </small>
        </div>
        <div v-else class="d-flex align-items-center">
          <a class="btn btn-outline-light mr-3 disabled"
             href=""
          >
            <small>Volver a crear</small>
          </a>
          <a class="btn btn-outline-light mr-3"
             @click.prevent="deleteImage(ID)"
          >
            <small>Eliminar</small>
          </a>
          <small class="text-secondary lead">
            {{ Message }}
          </small>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.mr-3 {
  margin-right: 1rem;
}
</style>