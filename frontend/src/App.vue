<script setup lang="ts">
import { ref } from 'vue';
import { Upload, MessageSquare, BookOpen, Send, Loader2, CheckCircle2, AlertCircle } from 'lucide-vue-next';
import { apiService, type ChatMessage } from './services/api';
import MarkdownIt from 'markdown-it';
import DOMPurify from 'dompurify';

const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true
});

const renderMarkdown = (text: string) => {
  const html = md.render(text);
  return DOMPurify.sanitize(html);
};

const messages = ref<ChatMessage[]>([
  { role: 'mentor', text: 'Привіт! Я твій АІ-ментор. Завантаж навчальні матеріали, і я допоможу тобі їх вивчити.' }
]);

const userInput = ref('');
const isUploading = ref(false);
const isTyping = ref(false);
const uploadStatus = ref<{ type: 'success' | 'error', message: string } | null>(null);

const handleFileUpload = async (event: Event) => {
  const input = event.target as HTMLInputElement;
  if (!input.files?.length) return;

  const file = input.files[0];
  isUploading.value = true;
  uploadStatus.value = null;

  try {
    await apiService.uploadDocument(file);
    uploadStatus.value = { type: 'success', message: `Файл ${file.name} успішно завантажено та індексується.` };
  } catch (error) {
    uploadStatus.value = { type: 'error', message: 'Помилка при завантаженні файлу.' };
  } finally {
    isUploading.value = false;
    input.value = '';
  }
};

const sendMessage = async () => {
  if (!userInput.value.trim() || isTyping.value) return;

  const userText = userInput.value;
  userInput.value = '';
  messages.value.push({ role: 'user', text: userText });
  
  isTyping.value = true;
  const mentorMessage: ChatMessage = { role: 'mentor', text: '' };
  messages.value.push(mentorMessage);

  try {
    const stream = apiService.askQuestion(userText);
    for await (const chunk of stream) {
      mentorMessage.text += chunk;
    }
  } catch (error) {
    mentorMessage.text = 'Вибачте, сталася помилка при отриманні відповіді.';
  } finally {
    isTyping.value = false;
  }
};
</script>

<template>
  <div class="flex h-screen bg-slate-50 text-slate-900 font-sans">
    <!-- Sidebar -->
    <aside class="w-80 bg-white border-r border-slate-200 flex flex-col">
      <div class="p-6 border-bottom border-slate-100">
        <div class="flex items-center gap-2 mb-2">
          <BookOpen class="w-6 h-6 text-indigo-600" />
          <h1 class="text-xl font-bold tracking-tight">StudMentor</h1>
        </div>
        <p class="text-xs text-slate-500 font-medium uppercase tracking-wider">Навчальний Асистент</p>
      </div>

      <div class="flex-1 p-6 overflow-y-auto">
        <div class="mb-8">
          <h2 class="text-sm font-semibold text-slate-700 mb-4 flex items-center gap-2">
            <Upload class="w-4 h-4" /> Завантажити матеріали
          </h2>
          
          <label class="relative group cursor-pointer">
            <input type="file" @change="handleFileUpload" class="hidden" accept=".pdf" :disabled="isUploading">
            <div class="border-2 border-dashed border-slate-200 group-hover:border-indigo-400 transition-colors rounded-xl p-8 text-center bg-slate-50">
              <Upload v-if="!isUploading" class="w-8 h-8 mx-auto mb-2 text-slate-400 group-hover:text-indigo-500" />
              <Loader2 v-else class="w-8 h-8 mx-auto mb-2 text-indigo-500 animate-spin" />
              <p class="text-sm text-slate-600">Натисніть або перетягніть PDF</p>
            </div>
          </label>

          <div v-if="uploadStatus" :class="['mt-4 p-3 rounded-lg flex items-start gap-2 text-sm', 
            uploadStatus.type === 'success' ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700']">
            <CheckCircle2 v-if="uploadStatus.type === 'success'" class="w-4 h-4 mt-0.5 shrink-0" />
            <AlertCircle v-else class="w-4 h-4 mt-0.5 shrink-0" />
            <span>{{ uploadStatus.message }}</span>
          </div>
        </div>

        <div class="mt-auto">
          <div class="bg-indigo-50 rounded-xl p-4">
            <h3 class="text-xs font-bold text-indigo-700 uppercase mb-2">Як це працює?</h3>
            <p class="text-xs text-indigo-900 leading-relaxed">
              Завантажте PDF-файли з вашими конспектами або книгами. Я проаналізую їх і зможу відповісти на будь-які ваші запитання по темі.
            </p>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main Chat Area -->
    <main class="flex-1 flex flex-col min-w-0 bg-slate-50">
      <!-- Chat Header -->
      <header class="h-16 bg-white border-b border-slate-200 flex items-center px-8 shrink-0">
        <MessageSquare class="w-5 h-5 text-slate-400 mr-3" />
        <span class="font-semibold text-slate-700">Чат з Ментором</span>
      </header>

      <!-- Messages -->
      <div class="flex-1 overflow-y-auto p-8 space-y-6">
        <div v-for="(msg, idx) in messages" :key="idx" 
          :class="['flex', msg.role === 'user' ? 'justify-end' : 'justify-start']">
          <div :class="['max-w-[80%] rounded-2xl px-5 py-3 shadow-sm markdown-content', 
            msg.role === 'user' ? 'bg-indigo-600 text-white rounded-tr-none' : 'bg-white text-slate-800 border border-slate-100 rounded-tl-none']">
            <div v-html="renderMarkdown(msg.text)"></div>
          </div>
        </div>
        <div v-if="isTyping && messages[messages.length-1].text === ''" class="flex justify-start">
          <div class="bg-white border border-slate-100 rounded-2xl rounded-tl-none px-5 py-3 shadow-sm">
            <div class="flex gap-1 items-center h-5">
              <span class="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce"></span>
              <span class="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce [animation-delay:0.2s]"></span>
              <span class="w-1.5 h-1.5 bg-slate-300 rounded-full animate-bounce [animation-delay:0.4s]"></span>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <footer class="p-8 bg-gradient-to-t from-slate-50 shrink-0">
        <div class="max-w-4xl mx-auto relative">
          <textarea 
            v-model="userInput"
            @keydown.enter.prevent="sendMessage"
            placeholder="Запитайте щось у ментора..."
            class="w-full bg-white border border-slate-200 rounded-2xl px-6 py-4 pr-16 shadow-lg focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all resize-none h-16"
            rows="1"
          ></textarea>
          <button 
            @click="sendMessage"
            :disabled="!userInput.trim() || isTyping"
            class="absolute right-3 top-3 p-2 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 disabled:opacity-50 disabled:hover:bg-indigo-600 transition-colors"
          >
            <Send class="w-5 h-5" />
          </button>
        </div>
        <p class="text-center mt-4 text-xs text-slate-400 font-medium">
          StudMentor AI може помилятися. Перевіряйте важливу інформацію.
        </p>
      </footer>
    </main>
  </div>
</template>

<style>
/* Custom scrollbar for better look */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #e2e8f0;
  border-radius: 10px;
}
::-webkit-scrollbar-thumb:hover {
  background: #cbd5e1;
}

/* Markdown Styling */
.markdown-content {
  font-size: 15px;
  line-height: 1.6;
}
.markdown-content p {
  margin-bottom: 0.75rem;
}
.markdown-content p:last-child {
  margin-bottom: 0;
}
.markdown-content ul, .markdown-content ol {
  margin-bottom: 0.75rem;
  padding-left: 1.25rem;
}
.markdown-content ul {
  list-style-type: disc;
}
.markdown-content ol {
  list-style-type: decimal;
}
.markdown-content li {
  margin-bottom: 0.25rem;
}
.markdown-content code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  font-size: 0.9em;
  padding: 0.2rem 0.4rem;
  border-radius: 4px;
}

/* Style code based on background */
.bg-indigo-600 .markdown-content code {
  background-color: rgba(255, 255, 255, 0.2);
  color: white;
}
.bg-white .markdown-content code {
  background-color: #f1f5f9;
  color: #1e293b;
}

.markdown-content pre {
  margin-bottom: 0.75rem;
  padding: 1rem;
  border-radius: 8px;
  overflow-x: auto;
}
.bg-indigo-600 .markdown-content pre {
  background-color: rgba(0, 0, 0, 0.2);
}
.bg-white .markdown-content pre {
  background-color: #f8fafc;
  border: 1px solid #f1f5f9;
}

.markdown-content strong {
  font-weight: 600;
}
</style>
