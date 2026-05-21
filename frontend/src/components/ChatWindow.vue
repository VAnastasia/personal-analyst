<script setup>
import { nextTick, ref, watch } from "vue";
import { Send, Trash2 } from "lucide-vue-next";

import MessageBubble from "./MessageBubble.vue";
import { useChatStore } from "../stores/useChat";

const props = defineProps({
  sessionId: {
    type: String,
    required: true,
  },
});

const chat = useChatStore();
const draft = ref("");
const listRef = ref(null);

function scrollToBottom() {
  nextTick(() => {
    if (listRef.value) {
      listRef.value.scrollTop = listRef.value.scrollHeight;
    }
  });
}

function send(text = draft.value) {
  const value = text.trim();
  if (!value) return;
  draft.value = "";
  chat.ask(props.sessionId, value);
}

function onKeydown(event) {
  if (event.ctrlKey && event.key === "Enter") {
    event.preventDefault();
    send();
  }
}

watch(() => [chat.messages.length, chat.isLoading], scrollToBottom);
</script>

<template>
  <section class="chat-panel">
    <header class="chat-header">
      <div>
        <p class="eyebrow">Диалог по данным</p>
        <h2>{{ chat.currentModelMeta?.name || "Модель" }}</h2>
      </div>
      <button class="icon-text-button" type="button" @click="chat.clearMessages">
        <Trash2 :size="16" />
        <span>Очистить чат</span>
      </button>
    </header>

    <div ref="listRef" class="message-list">
      <div v-if="!chat.messages.length" class="empty-chat">
        <h2>Спросите что-нибудь о файле</h2>
        <div class="example-row example-row--compact">
          <button type="button" @click="send('Покажи краткое резюме данных')">Краткое резюме</button>
          <button type="button" @click="send('Построй график динамики')">График динамики</button>
          <button type="button" @click="send('Покажи топ-10 значений')">Топ-10</button>
        </div>
      </div>

      <MessageBubble
        v-for="message in chat.messages"
        :key="message.id"
        :message="message"
        @suggestion="send"
      />

      <div v-if="chat.isLoading" class="message-row message-row--assistant">
        <div class="message-bubble message-bubble--assistant typing-bubble">
          <span></span>
          <span></span>
          <span></span>
        </div>
      </div>
    </div>

    <form class="composer" @submit.prevent="send()">
      <textarea
        v-model="draft"
        rows="1"
        placeholder="Спросите про продажи, сегменты, динамику или аномалии"
        @keydown="onKeydown"
      ></textarea>
      <button class="send-button" type="submit" :disabled="chat.isLoading || !draft.trim()" aria-label="Отправить">
        <Send :size="18" />
      </button>
    </form>
  </section>
</template>
