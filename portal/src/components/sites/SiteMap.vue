<script setup>
import { LControl, LCircle, LMap, LTileLayer, LMarker, LPopup } from '@vue-leaflet/vue-leaflet';

const props = defineProps({
  site: {
    type: Object,
    required: true,
  },
})


</script>

<template>


<div class="map-view">
    <l-map
      ref="map"
      :zoom="13"
      :center="[props.site.lat,props.site.lon]"
      id="map"
    >
      <l-tile-layer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        layer-type="base"
        name="OpenStreetMap"
      ></l-tile-layer>


      <l-marker :lat-lng="[props.site.lat, props.site.lon]">
        <l-popup>
          <h3>Título: {{ props.site.nombre }}</h3>
          <span>Descripción: {{ props.site.descripcion_breve }}</span>
          <br />
        </l-popup>
      </l-marker>
    </l-map>
  </div>
</template>
<style scoped>
#map {
  z-index: 0;
  height: 400px !important;
  width: 100%;
}

</style>