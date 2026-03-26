<script setup lang="ts">
import {onMounted, defineProps} from "vue";

// Function to calculate the satellite position
import {calculateSatellitePosition} from "@/functions/Calculate";

// Importing the Cesium library and assets
import "cesium/Build/Cesium/Widgets/widgets.css";
import satLowPoly from "@/assets/satellite/low_poly_satellite.glb";
import {Ion, Viewer, Entity, Cartesian3, Quaternion, HeadingPitchRange, Math} from "cesium";

const props = defineProps({
  satelliteName: {
    type: String,
    required: true,
  },
});

onMounted(() => {

  Ion.defaultAccessToken = "EXAMPLE"

  // Create the Cesium viewer
  const viewer = new Viewer("cesiumContainer", {
    shouldAnimate: true,
  });

  // Hide the timeline, animation, fullscreen and navigation help button
  viewer.timeline.container.style.visibility = "hidden";
  viewer.animation.container.style.visibility = "hidden";
  viewer.fullscreenButton.container.style.visibility = "hidden";
  viewer.navigationHelpButton.container.style.visibility = "hidden";

  // Calculate the first satellite position
  const LatLongAlt = calculateSatellitePosition(props.satelliteName)
  // Set the offset for the camera
  const offset = new HeadingPitchRange(0, -90, 50000000)

  if (LatLongAlt) {
    let satellite = new Entity({
      name: props.satelliteName,
      position: Cartesian3.fromDegrees(LatLongAlt[1], LatLongAlt[0], LatLongAlt[2]),
      model:{
        uri: satLowPoly,
        minimumPixelSize: 128,
        maximumScale: 20000,
      },
      orientation: Quaternion.fromAxisAngle(Cartesian3.UNIT_Y, Math.toRadians(180)),
    });

    satellite.addProperty("timeOffset");

    viewer.entities.add(satellite);
    viewer.zoomTo(satellite, offset)

    async function updateSatellitePosition() {
      while(true) {
        const LastPos = calculateSatellitePosition(props.satelliteName)
        satellite.position = Cartesian3.fromDegrees(LastPos[1], LastPos[0], LastPos[2]);

        await new Promise(resolve => setTimeout(resolve, 1500));
      }
    }

    updateSatellitePosition();
  }
});
</script>

<template>
  <div id="cesiumContainer"></div>
</template>

<style scoped>
#cesiumContainer {
  border-radius: 5px;
  border: 2px solid #FFFFFF;
}
</style>