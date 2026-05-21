<script setup>
defineProps({
  suggestions: {
    type: Array,
    required: true,
  },
});

defineEmits(["select"]);
</script>

<template>
  <div class="suggestion-chips">
    <button v-for="suggestion in suggestions" :key="suggestion" type="button" @click="$emit('select', suggestion)">
      {{ suggestion }}
    </button>
  </div>
</template>
