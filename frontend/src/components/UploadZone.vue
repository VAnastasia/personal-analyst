<script setup>
import { computed, ref } from "vue";
import { FileUp, LoaderCircle, Sparkles } from "lucide-vue-next";

import { uploadFile } from "../api";

const emit = defineEmits(["uploaded"]);

const fileInput = ref(null);
const isDragging = ref(false);
const isUploading = ref(false);
const error = ref("");
const selectedFile = ref(null);

const fileName = computed(() => selectedFile.value?.name || "CSV, XLSX или XLS");
const examples = ["Покажи топ-10 по продажам", "Какой месяц был лучшим?", "Построй график динамики"];

function openPicker() {
  fileInput.value?.click();
}

async function handleFile(file) {
  if (!file) return;
  selectedFile.value = file;
  error.value = "";
  isUploading.value = true;

  try {
    const payload = await uploadFile(file);
    emit("uploaded", payload);
  } catch (requestError) {
    error.value = requestError instanceof Error ? requestError.message : "Не удалось загрузить файл";
  } finally {
    isUploading.value = false;
  }
}

function handleDrop(event) {
  isDragging.value = false;
  handleFile(event.dataTransfer.files?.[0]);
}
</script>

<template>
  <section class="upload-screen">
    <div class="upload-header">
      <div class="brand-mark brand-mark--large">
        <Sparkles :size="28" />
      </div>
      <p class="eyebrow">Personal Analyst</p>
      <h1>Загрузите датасет и задайте вопрос</h1>
    </div>

    <button
      class="upload-zone"
      :class="{ 'upload-zone--dragging': isDragging }"
      type="button"
      @click="openPicker"
      @dragover.prevent="isDragging = true"
      @dragleave.prevent="isDragging = false"
      @drop.prevent="handleDrop"
    >
      <LoaderCircle v-if="isUploading" class="spin" :size="34" />
      <FileUp v-else :size="38" />
      <span>{{ isUploading ? "Загружаю файл" : fileName }}</span>
      <small>Перетащите файл сюда или выберите его с диска</small>
    </button>

    <input ref="fileInput" type="file" accept=".csv,.xlsx,.xls" hidden @change="handleFile($event.target.files?.[0])" />

    <p v-if="error" class="form-error">{{ error }}</p>

    <div class="example-row" aria-label="Примеры вопросов">
      <span v-for="example in examples" :key="example">{{ example }}</span>
    </div>
  </section>
</template>
