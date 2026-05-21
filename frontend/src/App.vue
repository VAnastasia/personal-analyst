<script setup>
import { computed, onMounted, ref } from "vue";
import { Database, FileSpreadsheet, RefreshCw } from "lucide-vue-next";

import ChatWindow from "./components/ChatWindow.vue";
import ModelSelector from "./components/ModelSelector.vue";
import UploadZone from "./components/UploadZone.vue";
import { useChatStore } from "./stores/useChat";

const chat = useChatStore();
const session = ref(null);

const shapeLabel = computed(() => {
  if (!session.value) return "";
  return `${session.value.shape.rows.toLocaleString("ru-RU")} строк / ${session.value.shape.columns.toLocaleString("ru-RU")} колонок`;
});

onMounted(() => {
  chat.loadModels();
});

function handleUploaded(payload) {
  session.value = payload;
  chat.clearMessages();
}

function resetFile() {
  session.value = null;
  chat.clearMessages();
}
</script>

<template>
  <main class="app-shell" :class="{ 'app-shell--chat': session }">
    <UploadZone v-if="!session" @uploaded="handleUploaded" />

    <template v-else>
      <aside class="sidebar">
        <div class="brand-row">
          <div class="brand-mark">
            <Database :size="19" />
          </div>
          <div>
            <p class="eyebrow">Personal Analyst</p>
            <h1>AI-аналитик</h1>
          </div>
        </div>

        <section class="sidebar-section">
          <div class="file-heading">
            <FileSpreadsheet :size="18" />
            <div>
              <h2>{{ session.filename }}</h2>
              <p>{{ shapeLabel }}</p>
            </div>
          </div>
          <div class="meta-grid">
            <span>Колонки</span>
            <strong>{{ session.columns.length }}</strong>
            <span>Типы</span>
            <strong>{{ Object.keys(session.dtypes).length }}</strong>
          </div>
        </section>

        <section class="sidebar-section">
          <ModelSelector />
        </section>

        <section class="sidebar-section preview-section">
          <h2>Превью</h2>
          <div class="preview-table-shell">
            <table>
              <thead>
                <tr>
                  <th v-for="column in session.columns.slice(0, 4)" :key="column">{{ column }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(row, index) in session.preview" :key="index">
                  <td v-for="column in session.columns.slice(0, 4)" :key="column">{{ row[column] ?? "—" }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <button class="secondary-action" type="button" @click="resetFile">
          <RefreshCw :size="16" />
          <span>Сменить файл</span>
        </button>
      </aside>

      <ChatWindow :session-id="session.session_id" />
    </template>
  </main>
</template>
