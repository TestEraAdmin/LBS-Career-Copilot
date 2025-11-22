<script setup lang="ts">
import { ref, nextTick, watch, computed } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'
import { marked } from 'marked'

const store = useOrchestratorStore()

// Configure marked for safe rendering
marked.setOptions({
  breaks: true,
  gfm: true
})

// Render markdown to HTML
function renderMarkdown(text: string): string {
  return marked.parse(text) as string
}
const updatesContainer = ref<HTMLElement | null>(null)

// Auto-scroll to bottom when new updates arrive
watch(() => store.chatMessages.length, async () => {
  await nextTick()
  scrollToBottom()
})

watch(() => store.currentThinking, async () => {
  await nextTick()
  scrollToBottom()
})

watch(() => store.actionHistory.length, async () => {
  await nextTick()
  scrollToBottom()
})

function scrollToBottom() {
  if (updatesContainer.value) {
    updatesContainer.value.scrollTop = updatesContainer.value.scrollHeight
  }
}

function formatTime(dateStr: string): string {
  return new Date(dateStr).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Group updates by type
const orchestratorMessages = computed(() => {
  return store.chatMessages.filter(m => m.sender_type === 'orchestrator')
})

const userMessages = computed(() => {
  return store.chatMessages.filter(m => m.sender_type === 'user')
})
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Hint bar -->
    <div class="px-3 py-2 border-b border-gray-800/50 flex items-center justify-between text-xs text-gray-500">
      <span>Career conversation</span>
      <kbd class="px-1.5 py-0.5 bg-gray-800 rounded">⌘K</kbd>
    </div>

    <!-- Updates Stream -->
    <div
      ref="updatesContainer"
      class="flex-1 overflow-y-auto p-4 space-y-3"
    >
      <!-- Welcome state when empty -->
      <div v-if="store.chatMessages.length === 0 && !store.currentThinking" class="py-8 text-center">
        <div class="text-4xl mb-3">🎯</div>
        <h3 class="text-lg font-medium text-gray-200">LBS Career Agent</h3>
        <p class="text-sm text-gray-400 mt-2">
          Press <kbd class="px-1.5 py-0.5 text-xs bg-gray-800 rounded">⌘K</kbd> to start
        </p>
        <p class="text-xs text-gray-500 mt-4">
          Responses will appear here
        </p>
      </div>

      <!-- Current Thinking -->
      <div v-if="store.currentThinking && store.isTyping" class="bg-gray-800/50 border border-blue-500/30 rounded-lg p-3 mb-3">
        <div class="flex items-start gap-3">
          <div class="mt-0.5">
            <div class="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
          </div>
          <div class="flex-1 min-w-0">
            <div class="text-xs font-medium text-blue-400 mb-1">Processing</div>
            <div class="text-sm text-gray-300">
              {{ store.currentThinking }}
            </div>
          </div>
        </div>
      </div>

      <!-- Message History -->
      <div
        v-for="message in store.chatMessages"
        :key="message.id"
        class="rounded-lg"
      >
        <!-- User Request -->
        <div v-if="message.sender_type === 'user'" class="bg-gray-800 border border-gray-700 rounded-lg p-3">
          <div class="flex items-start gap-3">
            <div class="text-gray-400 mt-0.5">
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <div class="flex-1">
              <div class="text-xs font-medium text-gray-500 mb-1">Your Request</div>
              <div class="text-sm text-gray-200">{{ message.message }}</div>
              <div class="text-xs text-gray-600 mt-2">{{ formatTime(message.created_at) }}</div>
            </div>
          </div>
        </div>

        <!-- Orchestrator Response -->
        <div v-else-if="message.sender_type === 'orchestrator'" class="bg-gray-800/50 border border-gray-700 rounded-lg p-3">
          <div class="flex items-start gap-3">
            <div class="text-blue-400 mt-0.5">
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
            <div class="flex-1">
              <div class="text-xs font-medium text-blue-400 mb-1">Response</div>
              <div class="text-sm text-gray-200 markdown-content" v-html="renderMarkdown(message.message)"></div>
              <div class="text-xs text-gray-600 mt-2">{{ formatTime(message.created_at) }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Typing indicator -->
      <div v-if="store.isTyping && !store.currentThinking" class="bg-gray-800/30 border border-gray-700 rounded-lg p-3">
        <div class="flex items-center gap-3">
          <div class="flex items-center gap-1">
            <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 0ms"></span>
            <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 150ms"></span>
            <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 300ms"></span>
          </div>
          <span class="text-xs text-gray-500">Processing...</span>
        </div>
      </div>
    </div>

    <!-- Footer with status -->
    <div class="p-3 border-t border-gray-800 bg-gray-950">
      <div class="flex items-center justify-between text-xs text-gray-500">
        <span>{{ store.activeAgents.length }} agents active</span>
        <span>{{ store.totalTokens.toLocaleString() }} tokens</span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.markdown-content :deep(a) {
  color: #60a5fa;
  text-decoration: underline;
  cursor: pointer;
}

.markdown-content :deep(a:hover) {
  color: #93c5fd;
}

.markdown-content :deep(strong) {
  font-weight: 600;
  color: #f3f4f6;
}

.markdown-content :deep(p) {
  margin-bottom: 0.5rem;
}

.markdown-content :deep(p:last-child) {
  margin-bottom: 0;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  margin-left: 1.25rem;
  margin-bottom: 0.5rem;
}

.markdown-content :deep(li) {
  margin-bottom: 0.25rem;
}

.markdown-content :deep(hr) {
  border-color: #374151;
  margin: 0.75rem 0;
}

.markdown-content :deep(code) {
  background-color: #1f2937;
  padding: 0.125rem 0.25rem;
  border-radius: 0.25rem;
  font-size: 0.875em;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3) {
  font-weight: 600;
  margin-bottom: 0.5rem;
  color: #f3f4f6;
}

.markdown-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 0.5rem;
}

.markdown-content :deep(th),
.markdown-content :deep(td) {
  border: 1px solid #374151;
  padding: 0.25rem 0.5rem;
  text-align: left;
}

.markdown-content :deep(th) {
  background-color: #1f2937;
}
</style>
