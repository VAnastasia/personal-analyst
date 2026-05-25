<script setup>
import { computed } from "vue";
import { Chart as ChartComponent } from "vue-chartjs";
import { Chart as ChartJS, registerables } from "chart.js";

ChartJS.register(...registerables);

const props = defineProps({
  config: {
    type: Object,
    required: true,
  },
});

const options = computed(() => ({
  ...props.config.options,
  interaction: { intersect: false, mode: "index" },
}));
</script>

<template>
  <div class="chart-shell">
    <ChartComponent :type="config.type" :data="config.data" :options="options" />
  </div>
</template>
