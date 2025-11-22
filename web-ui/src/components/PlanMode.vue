<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'

const store = useOrchestratorStore()

// Wizard state
const currentStep = ref(0)
const selections = ref<Record<number, string>>({})
const customInput = ref('')
const isExecuting = ref(false)

// Reset wizard when opened
watch(() => store.isPlanMode, (isOpen) => {
  if (isOpen) {
    currentStep.value = 0
    selections.value = {}
    customInput.value = ''
    isExecuting.value = false
  }
})

// Wizard steps configuration
interface WizardOption {
  id: string
  label: string
  description: string
  icon: string
}

interface WizardStep {
  question: string
  options: WizardOption[]
  allowCustom: boolean
  dependsOn?: { step: number; value: string }
}

const wizardSteps: WizardStep[] = [
  {
    question: "What would you like to do?",
    options: [
      { id: 'jobs', label: 'Find Jobs', description: 'Search for positions and manage applications', icon: '🔍' },
      { id: 'interview', label: 'Interview Prep', description: 'Prepare for upcoming interviews', icon: '🎯' },
      { id: 'network', label: 'Network', description: 'Connect with alumni and professionals', icon: '🤝' },
      { id: 'resources', label: 'Get Resources', description: 'Find guides, templates, and materials', icon: '📚' },
    ],
    allowCustom: true
  },
  // Step 2 for Jobs
  {
    question: "What type of role are you looking for?",
    options: [
      { id: 'consulting', label: 'Consulting', description: 'Strategy, management consulting', icon: '📊' },
      { id: 'tech', label: 'Technology', description: 'PM, engineering, data roles', icon: '💻' },
      { id: 'finance', label: 'Finance', description: 'Investment banking, PE, VC', icon: '💰' },
      { id: 'other', label: 'Other', description: 'Marketing, operations, etc.', icon: '🎨' },
    ],
    allowCustom: true,
    dependsOn: { step: 0, value: 'jobs' }
  },
  // Step 2 for Interview
  {
    question: "What type of interview are you preparing for?",
    options: [
      { id: 'case', label: 'Case Interview', description: 'Consulting-style cases', icon: '🧩' },
      { id: 'behavioral', label: 'Behavioral', description: 'STAR format, leadership stories', icon: '💬' },
      { id: 'technical', label: 'Technical', description: 'Coding, system design, or finance', icon: '⚙️' },
      { id: 'full-prep', label: 'Full Prep Plan', description: 'Comprehensive preparation', icon: '📋' },
    ],
    allowCustom: true,
    dependsOn: { step: 0, value: 'interview' }
  },
  // Step 2 for Network
  {
    question: "Who would you like to connect with?",
    options: [
      { id: 'alumni', label: 'LBS Alumni', description: 'Graduates working at target companies', icon: '🎓' },
      { id: 'students', label: 'Current Students', description: 'Peers with relevant experience', icon: '👥' },
      { id: 'draft', label: 'Draft Outreach', description: 'Help me write messages', icon: '✉️' },
    ],
    allowCustom: true,
    dependsOn: { step: 0, value: 'network' }
  },
  // Step 2 for Resources
  {
    question: "What resources do you need?",
    options: [
      { id: 'guides', label: 'Study Guides', description: 'Interview prep materials', icon: '📖' },
      { id: 'templates', label: 'Templates', description: 'Resume, cover letter templates', icon: '📄' },
      { id: 'trackers', label: 'Trackers', description: 'Application, networking trackers', icon: '📊' },
    ],
    allowCustom: true,
    dependsOn: { step: 0, value: 'resources' }
  },
  // Step 3: Company/Specifics
  {
    question: "Any specific companies or details?",
    options: [
      { id: 'mbb', label: 'MBB', description: 'McKinsey, BCG, Bain', icon: '🏢' },
      { id: 'faang', label: 'Big Tech', description: 'Google, Meta, Amazon, etc.', icon: '🌐' },
      { id: 'banks', label: 'Banks', description: 'Goldman, Morgan Stanley, etc.', icon: '🏦' },
      { id: 'any', label: 'No preference', description: 'Show me all options', icon: '🔄' },
    ],
    allowCustom: true
  }
]

// Get current step based on selections
const activeStep = computed(() => {
  if (currentStep.value === 0) return wizardSteps[0]

  // Find the appropriate step based on previous selection
  const firstSelection = selections.value[0]

  if (currentStep.value === 1) {
    // Find step that depends on first selection
    const dependentStep = wizardSteps.find(s =>
      s.dependsOn?.step === 0 && s.dependsOn?.value === firstSelection
    )
    return dependentStep || wizardSteps[5] // Default to company step
  }

  if (currentStep.value === 2) {
    return wizardSteps[5] // Company/specifics step
  }

  return null
})

// Check if we're at the summary step
const isSummaryStep = computed(() => {
  return currentStep.value >= 3 || (currentStep.value === 2 && !activeStep.value)
})

// Generate plan summary
const planSummary = computed(() => {
  const parts: string[] = []

  // First selection
  const first = selections.value[0]
  if (first) {
    const option = wizardSteps[0].options.find(o => o.id === first)
    parts.push(option ? option.label : first)
  }

  // Second selection
  const second = selections.value[1]
  if (second) {
    const step = wizardSteps.find(s => s.dependsOn?.value === first)
    const option = step?.options.find(o => o.id === second)
    parts.push(option ? option.label : second)
  }

  // Third selection
  const third = selections.value[2]
  if (third) {
    const option = wizardSteps[5].options.find(o => o.id === third)
    parts.push(option ? option.label : third)
  }

  return parts
})

// Generate the prompt to send to orchestrator
const generatedPrompt = computed(() => {
  const first = selections.value[0]
  const second = selections.value[1]
  const third = selections.value[2]

  let prompt = ''

  if (first === 'jobs') {
    prompt = `Find ${second || ''} jobs`
    if (third && third !== 'any') {
      const company = wizardSteps[5].options.find(o => o.id === third)
      prompt += ` at ${company?.label || third}`
    }
  } else if (first === 'interview') {
    prompt = `Help me prepare for ${second || 'interviews'}`
    if (third && third !== 'any') {
      const company = wizardSteps[5].options.find(o => o.id === third)
      prompt += ` at ${company?.label || third}`
    }
  } else if (first === 'network') {
    if (second === 'alumni') {
      prompt = 'Find alumni to network with'
    } else if (second === 'students') {
      prompt = 'Find current students to connect with'
    } else if (second === 'draft') {
      prompt = 'Help me draft networking outreach messages'
    } else {
      prompt = `Help me network: ${second}`
    }
    if (third && third !== 'any') {
      const company = wizardSteps[5].options.find(o => o.id === third)
      prompt += ` at ${company?.label || third}`
    }
  } else if (first === 'resources') {
    if (second === 'guides') {
      prompt = 'Find study guides and preparation materials'
    } else if (second === 'templates') {
      prompt = 'Find resume and cover letter templates'
    } else if (second === 'trackers') {
      prompt = 'Create a tracker spreadsheet for me'
    } else {
      prompt = `Find resources: ${second}`
    }
  } else {
    // Custom input
    prompt = first || ''
  }

  return prompt.trim()
})

function selectOption(optionId: string) {
  selections.value[currentStep.value] = optionId
  currentStep.value++
}

function handleCustomSubmit() {
  if (customInput.value.trim()) {
    selections.value[currentStep.value] = customInput.value.trim()
    customInput.value = ''
    currentStep.value++
  }
}

function goBack() {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

async function executePlan() {
  if (isExecuting.value) return

  isExecuting.value = true

  // Create session if needed
  if (!store.sessionId) {
    await store.createSession('demo-student')
  }

  // Add user message
  store.chatMessages.push({
    id: Date.now().toString(),
    sender_type: 'user',
    message: generatedPrompt.value,
    created_at: new Date().toISOString()
  })

  // Close plan mode
  store.togglePlanMode()

  // Send to orchestrator
  try {
    await store.sendMessage(generatedPrompt.value)
  } catch (error) {
    console.error('Error executing plan:', error)
  }
}

function close() {
  store.togglePlanMode()
}
</script>

<template>
  <!-- Backdrop -->
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="store.isPlanMode"
        class="fixed inset-0 bg-black/70 backdrop-blur-sm z-50"
        @click="close"
      />
    </Transition>

    <!-- Wizard Modal -->
    <Transition name="slide-up">
      <div
        v-if="store.isPlanMode"
        class="fixed top-[10%] left-1/2 -translate-x-1/2 w-full max-w-xl z-50"
      >
        <div class="bg-gray-900 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
          <!-- Header -->
          <div class="p-4 border-b border-gray-800 flex items-center justify-between">
            <div class="flex items-center gap-3">
              <div class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
                <svg class="w-4 h-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
                </svg>
              </div>
              <div>
                <h2 class="text-sm font-semibold text-white">Plan Mode</h2>
                <p class="text-xs text-gray-400">Step {{ currentStep + 1 }} of {{ isSummaryStep ? currentStep + 1 : '3' }}</p>
              </div>
            </div>
            <button
              @click="close"
              class="p-1.5 text-gray-400 hover:text-white hover:bg-gray-800 rounded transition-colors"
            >
              <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          <!-- Question/Options Step -->
          <div v-if="!isSummaryStep && activeStep" class="p-6">
            <h3 class="text-lg font-medium text-white mb-4">
              {{ activeStep.question }}
            </h3>

            <!-- Options Grid -->
            <div class="grid grid-cols-2 gap-3 mb-4">
              <button
                v-for="option in activeStep.options"
                :key="option.id"
                @click="selectOption(option.id)"
                class="p-4 bg-gray-800 hover:bg-gray-700 border border-gray-700 hover:border-blue-500 rounded-lg text-left transition-all group"
              >
                <div class="flex items-start gap-3">
                  <span class="text-2xl">{{ option.icon }}</span>
                  <div class="flex-1 min-w-0">
                    <div class="font-medium text-white group-hover:text-blue-400 transition-colors">
                      {{ option.label }}
                    </div>
                    <div class="text-xs text-gray-400 mt-0.5">
                      {{ option.description }}
                    </div>
                  </div>
                </div>
              </button>
            </div>

            <!-- Custom Input -->
            <div v-if="activeStep.allowCustom" class="mt-4">
              <div class="text-xs text-gray-500 mb-2">Or type something specific:</div>
              <div class="flex gap-2">
                <input
                  v-model="customInput"
                  @keydown.enter="handleCustomSubmit"
                  type="text"
                  placeholder="Type your request..."
                  class="flex-1 bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none focus:border-blue-500"
                />
                <button
                  @click="handleCustomSubmit"
                  :disabled="!customInput.trim()"
                  :class="[
                    'px-4 rounded-lg transition-colors',
                    customInput.trim()
                      ? 'bg-blue-600 hover:bg-blue-700 text-white'
                      : 'bg-gray-700 text-gray-500 cursor-not-allowed'
                  ]"
                >
                  →
                </button>
              </div>
            </div>
          </div>

          <!-- Summary Step -->
          <div v-else class="p-6">
            <h3 class="text-lg font-medium text-white mb-4">
              Ready to execute your plan?
            </h3>

            <!-- Plan Summary -->
            <div class="bg-gray-800 rounded-lg p-4 mb-4">
              <div class="text-xs text-gray-500 uppercase tracking-wider mb-2">Your Plan</div>
              <div class="flex items-center gap-2 flex-wrap">
                <span
                  v-for="(part, index) in planSummary"
                  :key="index"
                  class="inline-flex items-center"
                >
                  <span class="px-2 py-1 bg-blue-600/20 text-blue-400 rounded text-sm">
                    {{ part }}
                  </span>
                  <span v-if="index < planSummary.length - 1" class="mx-1 text-gray-600">→</span>
                </span>
              </div>
              <div class="mt-3 text-sm text-gray-300">
                "{{ generatedPrompt }}"
              </div>
            </div>

            <!-- Execute Button -->
            <button
              @click="executePlan"
              :disabled="isExecuting"
              class="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors flex items-center justify-center gap-2"
            >
              <span v-if="isExecuting">
                <svg class="w-5 h-5 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
                </svg>
              </span>
              <span v-else>
                <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </span>
              {{ isExecuting ? 'Executing...' : 'Execute Plan' }}
            </button>
          </div>

          <!-- Footer with navigation -->
          <div class="px-4 py-3 bg-gray-950 border-t border-gray-800 flex items-center justify-between">
            <button
              v-if="currentStep > 0"
              @click="goBack"
              class="flex items-center gap-1 text-sm text-gray-400 hover:text-white transition-colors"
            >
              <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
              </svg>
              Back
            </button>
            <div v-else></div>

            <div class="flex items-center gap-2 text-xs text-gray-500">
              <kbd class="px-1.5 py-0.5 bg-gray-800 rounded">ESC</kbd>
              <span>to close</span>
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
