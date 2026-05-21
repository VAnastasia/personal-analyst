<script setup>
import { ref } from "vue";
import { Check, Copy } from "lucide-vue-next";

import ChartRenderer from "./ChartRenderer.vue";
import SuggestionChips from "./SuggestionChips.vue";
import TableRenderer from "./TableRenderer.vue";

defineProps({
  message: {
    type: Object,
    required: true,
  },
});

const emit = defineEmits(["suggestion"]);
const copied = ref(false);

async function copyText(text) {
  if (!text) return;
  await navigator.clipboard.writeText(text);
  copied.value = true;
  setTimeout(() => {
    copied.value = false;
  }, 1200);
}
</script>

<template>
  <div class="message-row" :class="`message-row--${message.role}`">
    <article class="message-bubble" :class="[`message-bubble--${message.role}`, { 'message-bubble--error': message.tone === 'error' }]">
      <button v-if="message.role === 'assistant'" class="copy-button" type="button" title="Скопировать" @click="copyText(message.text)">
        <Check v-if="copied" :size="15" />
        <Copy v-else :size="15" />
      </button>

      <p v-if="message.text" class="message-text">{{ message.text }}</p>

      <ChartRenderer v-if="message.chartConfig" :config="message.chartConfig" />
      <TableRenderer v-if="message.tableData" :table-data="message.tableData" />

      <SuggestionChips
        v-if="message.role === 'assistant' && message.suggestions?.length"
        :suggestions="message.suggestions"
        @select="emit('suggestion', $event)"
      />
    </article>
  </div>
</template>
