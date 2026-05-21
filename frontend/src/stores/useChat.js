import { defineStore } from "pinia";
import { computed, ref } from "vue";

import { getModels, sendMessage } from "../api";

export const useChatStore = defineStore("chat", () => {
  const messages = ref([]);
  const isLoading = ref(false);
  const currentModel = ref("openai/gpt-4o-mini");
  const models = ref([]);
  const error = ref("");

  const currentModelMeta = computed(() => models.value.find((model) => model.id === currentModel.value));

  async function loadModels() {
    models.value = await getModels();
    if (!models.value.some((model) => model.id === currentModel.value) && models.value[0]) {
      currentModel.value = models.value[0].id;
    }
  }

  function setModel(modelId) {
    currentModel.value = modelId;
  }

  function clearMessages() {
    messages.value = [];
    error.value = "";
  }

  function asApiHistory() {
    return messages.value
      .filter((message) => message.role === "user" || message.role === "assistant")
      .map((message) => ({ role: message.role, content: message.text || "" }));
  }

  async function ask(sessionId, text) {
    if (!text.trim() || isLoading.value) return;

    error.value = "";
    const history = asApiHistory();
    messages.value.push({
      id: crypto.randomUUID(),
      role: "user",
      text: text.trim(),
    });
    isLoading.value = true;

    try {
      const answer = await sendMessage({
        sessionId,
        message: text.trim(),
        model: currentModel.value,
        history,
      });

      messages.value.push({
        id: crypto.randomUUID(),
        role: "assistant",
        text: answer.text,
        chartConfig: answer.chart_config,
        tableData: answer.table_data,
        suggestions: answer.suggestions || [],
      });
    } catch (requestError) {
      const message = requestError instanceof Error ? requestError.message : "Не удалось получить ответ";
      error.value = message;
      messages.value.push({
        id: crypto.randomUUID(),
        role: "assistant",
        text: message,
        tone: "error",
      });
    } finally {
      isLoading.value = false;
    }
  }

  return {
    messages,
    isLoading,
    currentModel,
    currentModelMeta,
    models,
    error,
    ask,
    clearMessages,
    loadModels,
    setModel,
  };
});
