<script setup lang="ts">
import { ref, nextTick, watch, computed } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'

const store = useOrchestratorStore()
const messageInput = ref('')
const chatContainer = ref<HTMLElement | null>(null)
const isSending = ref(false)

// Auto-scroll to bottom when new messages arrive
watch(() => store.chatMessages.length, async () => {
  await nextTick()
  scrollToBottom()
})

// Also scroll when streaming
watch(() => store.isTyping, async (typing) => {
  if (typing) {
    await nextTick()
    scrollToBottom()
  }
})

function scrollToBottom() {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

const lastOrchestratorMessage = computed(() => {
  const orchestratorMessages = store.chatMessages.filter(m => m.sender_type === 'orchestrator')
  return orchestratorMessages[orchestratorMessages.length - 1]
})

async function sendMessage() {
  const message = messageInput.value.trim()
  if (!message || isSending.value) return

  isSending.value = true

  // If no session, create one first
  if (!store.sessionId) {
    await store.createSession('demo-student')
  }

  // Add user message to chat immediately
  store.chatMessages.push({
    id: Date.now().toString(),
    sender_type: 'user',
    message: message,
    created_at: new Date().toISOString()
  })

  // Clear input immediately
  messageInput.value = ''

  try {
    // Send to backend
    await store.sendMessage(message)
  } catch (error) {
    console.error('Error sending message:', error)
    // Add error message
    store.chatMessages.push({
      id: Date.now().toString(),
      sender_type: 'orchestrator',
      message: 'Sorry, there was an error processing your message. Please try again.',
      created_at: new Date().toISOString()
    })
  } finally {
    isSending.value = false
  }
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    sendMessage()
  }
}

function formatTime(dateStr: string): string {
  return new Date(dateStr).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit'
  })
}

// Example queries for empty state
const exampleQueries = [
  'Find PM internships at Google',
  'Prepare me for McKinsey interviews',
  'Find alumni at Bain to network with',
  'Get case interview study guides'
]

function useExample(query: string) {
  messageInput.value = query
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Header -->
    <div class="p-4 border-b border-gray-800">
      <h2 class="text-sm font-semibold text-gray-400 uppercase tracking-wider">
        Chat
      </h2>
      <p class="text-xs text-gray-500 mt-1">
        Ask about jobs, interviews, networking, or resources
      </p>
    </div>

    <!-- Messages -->
    <div
      ref="chatContainer"
      class="flex-1 overflow-y-auto p-4 space-y-4"
    >
      <!-- Welcome message when empty -->
      <div v-if="store.chatMessages.length === 0" class="py-8">
        <div class="text-center mb-6">
          <div class="text-4xl mb-3">🎯</div>
          <h3 class="text-lg font-medium text-gray-200">Welcome to LBS Career Agent!</h3>
          <p class="text-sm text-gray-400 mt-2">
            I coordinate specialized agents to help with your career journey.
          </p>
        </div>

        <!-- Example queries -->
        <div class="space-y-2">
          <p class="text-xs text-gray-500 text-center mb-2">Try asking:</p>
          <button
            v-for="query in exampleQueries"
            :key="query"
            @click="useExample(query)"
            class="w-full text-left px-3 py-2 bg-gray-800 hover:bg-gray-700 rounded-lg text-sm text-gray-300 transition-colors"
          >
            "{{ query }}"
          </button>
        </div>
      </div>

      <!-- Message bubbles -->
      <div
        v-for="message in store.chatMessages"
        :key="message.id"
        :class="[
          'flex',
          message.sender_type === 'user' ? 'justify-end' : 'justify-start'
        ]"
      >
        <div
          :class="[
            'max-w-[85%] rounded-lg px-4 py-3',
            message.sender_type === 'user'
              ? 'bg-blue-600 text-white'
              : message.sender_type === 'orchestrator'
              ? 'bg-gray-800 text-gray-100 border border-gray-700'
              : 'bg-gray-700 text-gray-100'
          ]"
        >
          <!-- Sender label for non-user messages -->
          <div
            v-if="message.sender_type !== 'user'"
            class="flex items-center gap-2 mb-2"
          >
            <span class="text-xs font-medium text-blue-400">
              {{ message.sender_type === 'orchestrator' ? 'LBS Career Advisor' : 'Agent' }}
            </span>
          </div>

          <!-- Message content with better formatting -->
          <div class="text-sm whitespace-pre-wrap leading-relaxed">
            {{ message.message }}
          </div>

          <!-- Timestamp -->
          <div
            :class="[
              'text-xs mt-2',
              message.sender_type === 'user' ? 'text-blue-200' : 'text-gray-500'
            ]"
          >
            {{ formatTime(message.created_at) }}
          </div>
        </div>
      </div>

      <!-- Typing indicator -->
      <div v-if="store.isTyping" class="flex justify-start">
        <div class="bg-gray-800 rounded-lg px-4 py-3 border border-gray-700">
          <div class="flex items-center gap-2">
            <span class="text-xs font-medium text-blue-400">LBS Career Advisor</span>
            <div class="flex items-center gap-1">
              <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 0ms"></span>
              <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 150ms"></span>
              <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style="animation-delay: 300ms"></span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Input -->
    <div class="p-4 border-t border-gray-800">
      <div class="flex gap-2">
        <div class="flex-1 relative">
          <textarea
            v-model="messageInput"
            @keydown="handleKeydown"
            :disabled="isSending"
            placeholder="Ask about jobs, interviews, networking..."
            rows="2"
            class="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:border-blue-500 disabled:opacity-50"
          ></textarea>
          <span class="absolute right-2 bottom-2 text-xs text-gray-500">
            ⏎ to send
          </span>
        </div>
        <button
          @click="sendMessage"
          :disabled="!messageInput.trim() || isSending"
          :class="[
            'px-4 rounded-lg transition-colors flex items-center justify-center',
            messageInput.trim() && !isSending
              ? 'bg-blue-600 hover:bg-blue-700 text-white'
              : 'bg-gray-700 text-gray-500 cursor-not-allowed'
          ]"
        >
          <svg
            v-if="isSending"
            class="w-5 h-5 animate-spin"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
          </svg>
          <svg
            v-else
            class="w-5 h-5"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>
