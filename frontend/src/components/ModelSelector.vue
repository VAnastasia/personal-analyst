<script setup>
import { computed, ref } from "vue";
import { BrainCircuit } from "lucide-vue-next";

import { useChatStore } from "../stores/useChat";

const chat = useChatStore();
const toast = ref("");

const groupedModels = computed(() => {
  return chat.models.reduce((groups, model) => {
    groups[model.provider] ||= [];
    groups[model.provider].push(model);
    return groups;
  }, {});
});

const providerClass = computed(() => `provider-dot--${(chat.currentModelMeta?.provider || "OpenAI").toLowerCase()}`);

function changeModel(event) {
  const modelId = event.target.value;
  chat.setModel(modelId);
  toast.value = `Модель изменена: ${chat.currentModelMeta?.name || modelId}`;
  setTimeout(() => {
    toast.value = "";
  }, 1800);
}
</script>

<template>
  <div class="model-selector">
    <label for="model-select">
      <BrainCircuit :size="17" />
      <span>Модель</span>
    </label>
    <div class="select-shell">
      <span class="provider-dot" :class="providerClass"></span>
      <select id="model-select" :value="chat.currentModel" @change="changeModel">
        <optgroup v-for="(items, provider) in groupedModels" :key="provider" :label="provider">
          <option v-for="model in items" :key="model.id" :value="model.id">{{ model.name }}</option>
        </optgroup>
      </select>
    </div>
    <p v-if="toast" class="toast">{{ toast }}</p>
  </div>
</template>
