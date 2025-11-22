<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick, computed } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'

const store = useOrchestratorStore()
const isOpen = ref(false)
const inputValue = ref('')
const inputRef = ref<HTMLInputElement | null>(null)
const fileInputRef = ref<HTMLInputElement | null>(null)
const isSending = ref(false)
const uploadedFile = ref<File | null>(null)

// Encouraging quotes for MBA students - action-oriented with smiles!
const encouragingQuotes = [
  { text: "Let's get that prep in! Your MBB dreams await 😊", emoji: "🎯" },
  { text: "Time to plan out your search! Let's go 💪", emoji: "🚀" },
  { text: "Back at it again! What are we tackling today? 😄", emoji: "✨" },
  { text: "Let's find you some great opportunities! Ready? 🙌", emoji: "🔍" },
  { text: "Prep time! Let's sharpen those case skills 😊", emoji: "📚" },
  { text: "Let's grow that network! Who should we reach out to? 🤝", emoji: "🌐" },
  { text: "Application time! Let's make it count 💪", emoji: "📝" },
  { text: "Let's track your progress and stay organized! 📊", emoji: "✅" },
  { text: "Ready to nail that interview? Let's prep! 😊", emoji: "🎤" },
  { text: "One step closer to your dream role! Let's go 🚀", emoji: "⭐" },
  { text: "Let's find some events to attend! Network awaits 🎉", emoji: "📅" },
  { text: "Time to research those firms! Let's dig in 🔎", emoji: "🏢" },
  { text: "You've got this! What can I help with today? 😄", emoji: "💼" },
  { text: "Let's turn those rejections into redirections! 💪", emoji: "🔄" },
  { text: "Career magic happens here! What's the plan? ✨", emoji: "🪄" }
]

// Random quote that changes when palette opens
const currentQuote = ref(encouragingQuotes[0])

watch(isOpen, (open) => {
  if (open) {
    // Pick a random quote when opening
    currentQuote.value = encouragingQuotes[Math.floor(Math.random() * encouragingQuotes.length)]
  }
})

// Keyboard shortcut handler
function handleKeydown(e: KeyboardEvent) {
  // Cmd+K or Ctrl+K to open
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
    e.preventDefault()
    isOpen.value = !isOpen.value
  }
  // Escape to close
  if (e.key === 'Escape' && isOpen.value) {
    e.preventDefault()
    isOpen.value = false
  }
}

// Focus input when opened
watch(isOpen, async (open) => {
  if (open) {
    await nextTick()
    inputRef.value?.focus()
  }
})

onMounted(() => {
  window.addEventListener('keydown', handleKeydown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
})

async function handleSubmit() {
  const message = inputValue.value.trim()
  if (!message || isSending.value) return

  isSending.value = true

  // Create session if needed
  if (!store.sessionId) {
    await store.createSession('demo-student')
  }

  // Add user message to chat
  store.chatMessages.push({
    id: Date.now().toString(),
    sender_type: 'user',
    message: message,
    created_at: new Date().toISOString()
  })

  // Clear input
  inputValue.value = ''

  try {
    await store.sendMessage(message)
  } catch (error) {
    console.error('Error:', error)
  } finally {
    isSending.value = false
  }
}

function handleInputKeydown(e: KeyboardEvent) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSubmit()
  }
}

// Example commands
const exampleCommands = [
  { icon: '🔍', label: 'Find jobs', command: 'Find PM internships at Google' },
  { icon: '📚', label: 'Get resources', command: 'Find case interview guides' },
  { icon: '🤝', label: 'Network', command: 'Find alumni at McKinsey' },
  { icon: '🎯', label: 'Interview prep', command: 'Prepare me for consulting interviews' },
  { icon: '📊', label: 'Create tracker', command: 'Create a job application tracker' }
]

// File upload handlers
function triggerFileUpload() {
  fileInputRef.value?.click()
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    uploadedFile.value = file
    // Pre-fill with a reference to the file
    if (!inputValue.value) {
      inputValue.value = `Create a tracker similar to my uploaded file: ${file.name}`
    }
  }
}

function removeFile() {
  uploadedFile.value = null
  if (fileInputRef.value) {
    fileInputRef.value.value = ''
  }
}

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

function useCommand(command: string) {
  inputValue.value = command
  inputRef.value?.focus()
}
</script>

<template>
  <!-- Backdrop -->
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
        @click="isOpen = false"
      />
    </Transition>

    <!-- Palette -->
    <Transition name="slide-up">
      <div
        v-if="isOpen"
        class="fixed top-[15%] left-1/2 -translate-x-1/2 w-full max-w-2xl z-50"
      >
        <div class="bg-gray-900 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
          <!-- Input Area -->
          <div class="p-4 border-b border-gray-800">
            <div class="flex items-center gap-3">
              <div class="text-gray-400">
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <input
                ref="inputRef"
                v-model="inputValue"
                @keydown="handleInputKeydown"
                type="text"
                placeholder="Ask the career advisor anything..."
                class="flex-1 bg-transparent text-white text-lg placeholder-gray-500 focus:outline-none"
                :disabled="isSending"
              />
              <div class="flex items-center gap-2">
                <!-- File upload button -->
                <button
                  @click="triggerFileUpload"
                  class="p-1.5 text-gray-400 hover:text-white hover:bg-gray-800 rounded transition-colors"
                  title="Upload file"
                >
                  <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15.172 7l-6.586 6.586a2 2 0 102.828 2.828l6.414-6.586a4 4 0 00-5.656-5.656l-6.415 6.585a6 6 0 108.486 8.486L20.5 13" />
                  </svg>
                </button>
                <input
                  ref="fileInputRef"
                  type="file"
                  accept=".xlsx,.xls,.csv"
                  class="hidden"
                  @change="handleFileSelect"
                />
                <kbd class="px-2 py-1 text-xs bg-gray-800 text-gray-400 rounded border border-gray-700">
                  {{ isSending ? '...' : '↵' }}
                </kbd>
              </div>
            </div>

            <!-- Uploaded file display -->
            <div v-if="uploadedFile" class="mt-3 flex items-center gap-2 p-2 bg-gray-800 rounded-lg">
              <div class="text-emerald-400">
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
              </div>
              <div class="flex-1 min-w-0">
                <div class="text-sm text-gray-200 truncate">{{ uploadedFile.name }}</div>
                <div class="text-xs text-gray-500">{{ formatFileSize(uploadedFile.size) }}</div>
              </div>
              <button
                @click="removeFile"
                class="p-1 text-gray-400 hover:text-red-400 transition-colors"
              >
                <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          <!-- Thinking/Progress Section -->
          <div v-if="store.isTyping || store.currentThinking" class="p-4 border-b border-gray-800 bg-gray-950">
            <div class="flex items-start gap-3">
              <div class="mt-1">
                <div class="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
              </div>
              <div class="flex-1 min-w-0">
                <div class="text-xs font-medium text-blue-400 mb-1">Thinking...</div>
                <div class="text-sm text-gray-400 font-mono">
                  {{ store.currentThinking || 'Processing your request...' }}
                </div>
              </div>
            </div>
          </div>

          <!-- Active Agents -->
          <div v-if="store.activeAgents.length > 0" class="p-4 border-b border-gray-800">
            <div class="text-xs font-medium text-gray-500 uppercase tracking-wider mb-3">
              Active Agents
            </div>
            <div class="space-y-2">
              <div
                v-for="agent in store.activeAgents"
                :key="agent.id"
                class="flex items-center gap-3 p-2 bg-gray-800/50 rounded-lg"
              >
                <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-medium text-gray-200">{{ agent.agent_type }}</div>
                  <div class="text-xs text-gray-500 truncate">{{ agent.task_description || 'Working...' }}</div>
                </div>
                <div class="text-xs text-gray-500">
                  {{ agent.input_tokens + agent.output_tokens }} tokens
                </div>
              </div>
            </div>
          </div>

          <!-- Encouraging Quote -->
          <div v-if="!inputValue && !store.isTyping" class="px-4 pt-4 pb-2">
            <div class="text-center">
              <span class="text-3xl mb-2 block">{{ currentQuote.emoji }}</span>
              <p class="text-base text-gray-200 font-medium">{{ currentQuote.text }}</p>
            </div>
          </div>

          <!-- Quick Commands -->
          <div v-if="!inputValue" class="p-4 pt-2">
            <div class="text-xs font-medium text-gray-500 uppercase tracking-wider mb-3">
              Quick Commands
            </div>
            <div class="grid grid-cols-2 gap-2">
              <button
                v-for="cmd in exampleCommands"
                :key="cmd.command"
                @click="useCommand(cmd.command)"
                class="flex items-center gap-2 p-3 bg-gray-800/50 hover:bg-gray-800 rounded-lg transition-colors text-left"
              >
                <span class="text-lg">{{ cmd.icon }}</span>
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-medium text-gray-200">{{ cmd.label }}</div>
                  <div class="text-xs text-gray-500 truncate">{{ cmd.command }}</div>
                </div>
              </button>
            </div>
          </div>

          <!-- Footer -->
          <div class="px-4 py-3 bg-gray-950 border-t border-gray-800 flex items-center justify-between">
            <div class="flex items-center gap-4 text-xs text-gray-500">
              <span class="flex items-center gap-1">
                <kbd class="px-1.5 py-0.5 bg-gray-800 rounded text-[10px]">⌘K</kbd>
                toggle
              </span>
              <span class="flex items-center gap-1">
                <kbd class="px-1.5 py-0.5 bg-gray-800 rounded text-[10px]">ESC</kbd>
                close
              </span>
            </div>
            <div class="text-xs text-gray-500">
              {{ store.isConnected ? '● Connected' : '○ Disconnected' }}
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-up-enter-active,
.slide-up-leave-active {
  transition: all 0.2s ease;
}
.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translate(-50%, -10px);
}
</style>
