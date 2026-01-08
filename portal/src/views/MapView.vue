<template>
  <div class="map-view">
    <l-map
      :key="mapKey"
      ref="map"
      v-model:zoom="zoom"
      :center="center"
      @update:zoom="zoomUpdated"
      @update:center="centerUpdated"
      id="map"
    >
      <l-tile-layer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        layer-type="base"
        name="OpenStreetMap"
      ></l-tile-layer>

      <l-control>
        <button v-if="showUpdateRadiusButton" @click="updateSearchRadius">
          Actualizar Radio de Búsqueda
        </button>
      </l-control>

      <l-circle 
        v-if="radius && radiusCenter"
        :lat-lng="radiusCenter" 
        :radius="radius" 
        color="green" 
        fill-color="green"
        :fill-opacity="0.2"
        :weight="2"
      />

      <div v-for="marker in markersToShow" :key="marker.id">
        <l-marker :lat-lng="[marker.lat, marker.lng]">
          <l-popup>
            <h3>Título: {{ marker.title }}</h3>
            <p>
              <span>Descripción: {{ marker.description }}</span>
              <br />
              <span>Creado por: {{ marker.email }}</span>
            </p>
          </l-popup>
        </l-marker>
      </div>
    </l-map>
  </div>
</template>

<script>
import { LControl, LCircle, LMap, LTileLayer, LMarker, LPopup } from '@vue-leaflet/vue-leaflet';
import { baseUrl as base } from '@/helpers/routes'

export default {
  components: {
    LControl,
    LMap,
    LTileLayer,
    LCircle,
    LMarker,
    LPopup
  },
  props: {
    allSites: {
      type: Array,
      default: () => []
    },
    initialLat: {
      type: [String, Number],
      default: null
    },
    initialLng: {
      type: [String, Number],
      default: null
    },
    initialRadius: {
      type: [String, Number],
      default: null
    }
  },
  data() {
    return {
      zoom: 16,
      center: [-34.9225692, -57.9531812],
      radius: null,
      radiusCenter: [-34.9225692, -57.9531812],
      markers: [],
      showErrorMessage: false,
      mapKey: 0,
    };
  },
  mounted() {
    // Inicializar con datos del store si existen
    this.initializeFromProps()
  },
  watch: {
    initialLat() {
      this.initializeFromProps()
    },
    initialLng() {
      this.initializeFromProps()
    },
    initialRadius() {
      this.initializeFromProps()
    }
  },
  computed: {
    showUpdateRadiusButton() {
      return this.centerHasChanged() || this.radius !== this.calculateNewRadius();
    },
    markersToShow() {
      if (this.radius) {
        return this.markers;
      } else {
        return (this.allSites || []).map(s => ({
          id: s.id,
          title: s.name || s.nombre || '',
          description: s.description || s.descripcion_breve || '',
          email: (s.creado_por && s.creado_por.email) || s.email || '',
          lat: s.lat != null ? Number(s.lat) : (s.latitude != null ? Number(s.latitude) : null),
          lng: s.lng != null ? Number(s.lng) : (s.longitude != null ? Number(s.longitude) : (s.lon != null ? Number(s.lon) : null))
        })).filter(m => m.lat != null && m.lng != null);
      }
    }
  },
  methods: {
    initializeFromProps() {
      if (this.initialLat && this.initialLng && this.initialRadius) {
        const newLat = Number(this.initialLat)
        const newLng = Number(this.initialLng)
        const newRadius = Number(this.initialRadius) * 1000
        
        this.center = [newLat, newLng]
        this.radiusCenter = [newLat, newLng]
        this.radius = newRadius
        
        // Esperar a que el DOM se actualice antes de hacer fetch
        this.$nextTick(() => {
          if (this.radius > 0) {
            this.fetchMarkers()
          }
        })
      } else {
        // Si no hay props iniciales, resetear el mapa
        this.radius = null
        this.radiusCenter = [-34.9225692, -57.9531812]
        this.center = [-34.9225692, -57.9531812]
        this.markers = []
      }
    },
    zoomUpdated(newZoom) {
      this.zoom = newZoom;
    },
    centerUpdated(newCenter) {
      this.center = [newCenter.lat, newCenter.lng];
    },
    async updateSearchRadius() {
      this.radius = this.calculateNewRadius();
      this.radiusCenter = this.center;
      this.fetchMarkers();
    },
    async fetchMarkers() {
     
      try {
        // backend expects radius in kilometers (radius_km) and GET params lat/lng
        const radius_km = Math.max(0.05, this.radius / 1000) // at least 50m -> 0.05 km
        const params = new URLSearchParams({
          lat: String(this.radiusCenter[0]),
          lng: String(this.radiusCenter[1]),
          radius_km: String(radius_km)
        })
        const url = `${base}/api/sites/advanced_search?${params.toString()}`
        const response = await fetch(url, { method: 'GET' })
        const json = await response.json()
        const list = Array.isArray(json.data) ? json.data : (Array.isArray(json) ? json : [])
        // normalize marker fields (use lat/lng when available)
        this.markers = list.map(s => ({
          id: s.id,
          title: s.name || s.nombre || '',
          description: s.description || s.descripcion_breve || '',
          email: (s.creado_por && s.creado_por.email) || s.email || '',
          lat: s.lat != null ? Number(s.lat) : (s.latitude != null ? Number(s.latitude) : null),
          lng: s.lng != null ? Number(s.lng) : (s.longitude != null ? Number(s.longitude) : (s.lon != null ? Number(s.lon) : null))
        })).filter(m => m.lat != null && m.lng != null)
        // Emitir evento para que el padre (SitesView) pueda sincronizar la lista
        try {
          const radius_km = Math.max(0.05, this.radius / 1000)
          this.$emit('radius-changed', { lat: this.radiusCenter[0], lng: this.radiusCenter[1], radius_km })
        } catch {
          // no crítico
        }
      } catch (error) {
        console.error('Error fetching markers:', error)
        this.markers = []
        this.showErrorMessage = true
      }
    },
    calculateNewRadius() {
      const minRadius = 50;
      const maxRadius = 5000000;
      const referenceZoom = 16;
      const referenceRadius = 500;

      const scale = Math.pow(2, referenceZoom - this.zoom);
      
      return Math.round(Math.max(minRadius, Math.min(maxRadius, referenceRadius * scale)));
    },
    centerHasChanged() {
      return this.radiusCenter[0] !== this.center[0] || this.radiusCenter[1] !== this.center[1];
    },
    clear() {
      // Restablece el estado inicial del mapa
      this.zoom = 16;
      this.center = [-34.9225692, -57.9531812];
      this.radius = null;
      this.radiusCenter = [-34.9225692, -57.9531812];
      this.markers = [];
      this.showErrorMessage = false;
      this.mapKey += 1;
    }
  }
};
</script>

<style scoped>
#map {
  height: 600px !important;
  border-radius: 6px;
  border: 1px solid #ddd;
  margin-top: 1em;
}
</style>
