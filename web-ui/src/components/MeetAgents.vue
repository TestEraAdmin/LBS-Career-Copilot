<script setup lang="ts">
import { ref } from 'vue'

const isOpen = ref(false)

function open() {
  isOpen.value = true
}

function close() {
  isOpen.value = false
}

// Expose the open method
defineExpose({ open })

// Agent information with specific descriptions and examples
const agents = [
  {
    id: 'resource-scout',
    name: 'Resource Scout',
    emoji: '🔍',
    personality: 'The Librarian',
    color: 'bg-amber-500',
    description: 'Searches through 100+ career resources in seconds. Finds the exact PDF, guide, or template you need from the LBS career library.',
    capabilities: [
      'Find "Victor Cheng LOMS framework" guide',
      'Search for "McKinsey PEI behavioral questions"',
      'Locate "M&A deal walkthrough" templates',
      'Get "PM interview prep" from beginner to advanced'
    ],
    quirk: 'Reads 100+ resources faster than you can say "case interview"'
  },
  {
    id: 'careersplus',
    name: 'CareersPlus Agent',
    emoji: '💼',
    personality: 'The Matchmaker',
    color: 'bg-blue-500',
    description: 'Direct access to the LBS CareersPlus portal. Searches live job postings, registers you for events, and tracks your applications.',
    capabilities: [
      'Search "Summer 2025 PM internships at Google"',
      'Find "BCG coffee chat" events this week',
      'Check status of your McKinsey application',
      'Register for "Goldman Sachs info session"'
    ],
    quirk: 'Knows every deadline before you do'
  },
  {
    id: 'networking',
    name: 'Networking Agent',
    emoji: '🤝',
    personality: 'The Connector',
    color: 'bg-purple-500',
    description: 'Finds LBS alumni and current students working at your target companies. Identifies warm introductions through shared backgrounds.',
    capabilities: [
      'Find "alumni at Bain London office"',
      'Search "MBA2024 students who interned at Amazon"',
      'Match by "consulting + healthcare background"',
      'Identify "alumni from your home country at McKinsey"'
    ],
    quirk: 'Believes everyone at LBS is 2 handshakes from your dream job'
  },
  {
    id: 'interview-coach',
    name: 'Interview Coach',
    emoji: '🎯',
    personality: 'The Mentor',
    color: 'bg-green-500',
    description: 'Prepares you for consulting cases, behavioral interviews, and company-specific questions. Provides frameworks and practice scenarios.',
    capabilities: [
      'Practice "market sizing: UK coffee shops"',
      'Prep "Tell me about yourself" for tech PMs',
      'Run through "BCG case: airline turnaround"',
      'Review "why McKinsey" answer structure'
    ],
    quirk: 'Has heard "my weakness is perfectionism" 10,000 times'
  },
  {
    id: 'excel-creator',
    name: 'Excel Creator',
    emoji: '📊',
    personality: 'The Organizer',
    color: 'bg-emerald-500',
    description: 'Creates professional Excel trackers and spreadsheets. Generates formatted files you can download and customize for your job search.',
    capabilities: [
      'Create "job application tracker with deadlines"',
      'Build "networking contacts by company" sheet',
      'Generate "case interview prep log" tracker',
      'Make "company research comparison" table'
    ],
    quirk: 'Dreams in VLOOKUP and conditional formatting'
  }
]

// System capabilities and limitations
const systemInfo = {
  canDo: [
    'Search and organize career resources',
    'Track job applications and events',
    'Find networking connections',
    'Prepare for interviews',
    'Create professional Excel trackers',
    'Run multiple tasks in parallel'
  ],
  cannotDo: [
    'Submit applications on your behalf (requires confirmation)',
    'Access external job boards (only LBS portal)',
    'Replace human judgment on career decisions',
    'Guarantee interview outcomes',
    'Access confidential recruiter notes'
  ]
}
</script>

<template>
  <!-- Backdrop -->
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm z-50"
        @click="close"
      />
    </Transition>

    <!-- Modal -->
    <Transition name="slide-up">
      <div
        v-if="isOpen"
        class="fixed top-[5%] left-1/2 -translate-x-1/2 w-full max-w-4xl max-h-[90vh] overflow-y-auto z-50"
      >
        <div class="bg-gray-900 border border-gray-700 rounded-xl shadow-2xl">
          <!-- Header -->
          <div class="p-6 border-b border-gray-800 sticky top-0 bg-gray-900 z-10">
            <div class="flex items-center justify-between">
              <div>
                <h2 class="text-xl font-semibold text-white">Meet Your Career Agents</h2>
                <p class="text-sm text-gray-400 mt-1">Your AI-powered career support team</p>
              </div>
              <button
                @click="close"
                class="p-2 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
              >
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>

          <!-- Agent Cards -->
          <div class="p-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
              <div
                v-for="agent in agents"
                :key="agent.id"
                class="bg-gray-800/50 border border-gray-700 rounded-lg p-4 hover:bg-gray-800/70 transition-colors"
              >
                <div class="flex items-start gap-3 mb-3">
                  <div :class="['w-10 h-10 rounded-lg flex items-center justify-center text-xl', agent.color]">
                    {{ agent.emoji }}
                  </div>
                  <div class="flex-1">
                    <h3 class="font-semibold text-white">{{ agent.name }}</h3>
                    <p class="text-xs text-gray-400 italic">"{{ agent.personality }}"</p>
                  </div>
                </div>

                <p class="text-sm text-gray-300 mb-3">{{ agent.description }}</p>

                <div class="mb-3">
                  <div class="text-xs font-medium text-gray-500 uppercase tracking-wider mb-2">Can help with:</div>
                  <ul class="space-y-1">
                    <li v-for="cap in agent.capabilities" :key="cap" class="text-xs text-gray-400 flex items-center gap-2">
                      <span class="w-1 h-1 bg-gray-500 rounded-full"></span>
                      {{ cap }}
                    </li>
                  </ul>
                </div>

                <div class="text-xs text-gray-500 italic border-t border-gray-700 pt-2">
                  ✨ {{ agent.quirk }}
                </div>
              </div>
            </div>

            <!-- System Capabilities -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <!-- What we can do -->
              <div class="bg-green-900/20 border border-green-800/50 rounded-lg p-4">
                <h3 class="font-semibold text-green-400 mb-3 flex items-center gap-2">
                  <span>✅</span> What we can do
                </h3>
                <ul class="space-y-2">
                  <li v-for="item in systemInfo.canDo" :key="item" class="text-sm text-gray-300 flex items-start gap-2">
                    <span class="text-green-500 mt-0.5">•</span>
                    {{ item }}
                  </li>
                </ul>
              </div>

              <!-- What we cannot do -->
              <div class="bg-red-900/20 border border-red-800/50 rounded-lg p-4">
                <h3 class="font-semibold text-red-400 mb-3 flex items-center gap-2">
                  <span>⚠️</span> Limitations
                </h3>
                <ul class="space-y-2">
                  <li v-for="item in systemInfo.cannotDo" :key="item" class="text-sm text-gray-300 flex items-start gap-2">
                    <span class="text-red-500 mt-0.5">•</span>
                    {{ item }}
                  </li>
                </ul>
              </div>
            </div>
          </div>

          <!-- Footer -->
          <div class="px-6 py-4 bg-gray-950 border-t border-gray-800 rounded-b-xl">
            <p class="text-xs text-gray-500 text-center">
              Press <kbd class="px-1.5 py-0.5 bg-gray-800 rounded text-[10px]">⌘K</kbd> to start chatting with your agents
            </p>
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
  transform: translate(-50%, -20px);
}
</style>
