<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'

const store = useOrchestratorStore()
const isExpanded = ref(false)
const selectedTaskId = ref<string | null>(null)

const agentLabels: Record<string, string> = {
  'resource-scout': 'Resource Scout',
  'careersplus': 'CareersPlus',
  'networking': 'Networking',
  'interview-coach': 'Interview Coach'
}

const agentIcons: Record<string, string> = {
  'resource-scout': '📚',
  'careersplus': '💼',
  'networking': '🤝',
  'interview-coach': '🎯'
}

// Track time elapsed for in-progress tasks
const taskTimers = ref<Record<string, number>>({})

// Update timers every second
setInterval(() => {
  store.tasks.forEach(task => {
    if (task.status === 'in_progress') {
      if (!taskTimers.value[task.id]) {
        taskTimers.value[task.id] = Date.now()
      }
    }
  })
}, 1000)

function getElapsedTime(taskId: string): string {
  const startTime = taskTimers.value[taskId]
  if (!startTime) return ''
  const elapsed = Math.floor((Date.now() - startTime) / 1000)
  if (elapsed < 60) return `${elapsed}s`
  return `${Math.floor(elapsed / 60)}m ${elapsed % 60}s`
}

function toggleExpand() {
  isExpanded.value = !isExpanded.value
}

function selectTask(taskId: string) {
  selectedTaskId.value = selectedTaskId.value === taskId ? null : taskId
}

// Get progress steps for an agent
function getAgentSteps(agentId: string): string[] {
  return store.agentProgress[agentId]?.steps || []
}

function getCurrentStep(agentId: string): string {
  return store.agentProgress[agentId]?.currentStep || ''
}

// Get the agent for a task
function getTaskAgent(task: any) {
  return store.agents.find(a => a.agent_type === task.agent_type && a.status !== 'completed')
}

const hasActiveWork = computed(() => {
  return store.tasks.some(t => t.status === 'in_progress') || store.activeAgents.length > 0
})
</script>

<template>
  <div class="bg-gray-900">
    <!-- Collapsed View -->
    <div
      class="px-6 py-3 cursor-pointer hover:bg-gray-800/50 transition-colors"
      @click="toggleExpand"
    >
      <div class="flex items-center gap-4">
        <!-- Expand indicator -->
        <button class="text-gray-400 hover:text-gray-200 transition-colors">
          <svg
            class="w-4 h-4 transition-transform"
            :class="{ 'rotate-180': isExpanded }"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 15l7-7 7 7" />
          </svg>
        </button>

        <!-- Header -->
        <div class="flex items-center gap-2">
          <div v-if="hasActiveWork" class="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
          <h3 class="text-sm font-semibold text-gray-400">Task Progress</h3>
          <span class="text-xs text-gray-500">
            {{ store.completedTasks.length }}/{{ store.tasks.length }}
          </span>
        </div>

        <!-- Compact task list -->
        <div class="flex-1 flex items-center gap-4 overflow-x-auto">
          <span v-if="store.tasks.length === 0" class="text-sm text-gray-500">
            No active tasks
          </span>

          <div
            v-for="task in store.tasks"
            :key="task.id"
            class="flex items-center gap-2 flex-shrink-0"
          >
            <span
              :class="[
                'flex-shrink-0',
                task.status === 'completed' ? 'text-green-500' :
                task.status === 'in_progress' ? 'text-blue-500' :
                task.status === 'failed' ? 'text-red-500' :
                'text-gray-500'
              ]"
            >
              <svg v-if="task.status === 'completed'" class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/>
              </svg>
              <svg v-else-if="task.status === 'in_progress'" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
              </svg>
              <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <circle cx="12" cy="12" r="10" stroke-width="2"/>
              </svg>
            </span>

            <span
              :class="[
                'text-sm max-w-xs truncate',
                task.status === 'completed' ? 'text-gray-500' :
                task.status === 'in_progress' ? 'text-gray-200' :
                'text-gray-400'
              ]"
            >
              {{ task.description }}
            </span>

            <span v-if="task.status === 'in_progress'" class="text-xs text-blue-400 font-mono">
              {{ getElapsedTime(task.id) }}
            </span>
          </div>
        </div>

        <!-- Current thinking indicator -->
        <div v-if="store.currentThinking" class="flex items-center gap-2 text-xs text-gray-400 max-w-xs">
          <span class="truncate font-mono">{{ store.currentThinking }}</span>
        </div>
      </div>
    </div>

    <!-- Expanded View -->
    <Transition name="slide">
      <div v-if="isExpanded" class="border-t border-gray-800 max-h-80 overflow-y-auto">
        <!-- Terminal-like header -->
        <div class="px-6 py-2 bg-gray-950 border-b border-gray-800 flex items-center justify-between">
          <div class="flex items-center gap-2">
            <div class="flex gap-1.5">
              <div class="w-3 h-3 rounded-full bg-red-500/80" />
              <div class="w-3 h-3 rounded-full bg-yellow-500/80" />
              <div class="w-3 h-3 rounded-full bg-green-500/80" />
            </div>
            <span class="text-xs text-gray-500 ml-2 font-mono">task-tracker</span>
          </div>
          <span class="text-xs text-gray-600 font-mono">
            {{ store.agents.length }} agents | {{ store.tasks.length }} tasks
          </span>
        </div>

        <!-- Task list with details -->
        <div class="divide-y divide-gray-800">
          <div
            v-for="task in store.tasks"
            :key="task.id"
            class="hover:bg-gray-800/30 transition-colors"
          >
            <!-- Task header -->
            <div
              class="px-6 py-3 flex items-center gap-3 cursor-pointer"
              @click="selectTask(task.id)"
            >
              <!-- Expand icon -->
              <svg
                class="w-3 h-3 text-gray-500 transition-transform flex-shrink-0"
                :class="{ 'rotate-90': selectedTaskId === task.id }"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path fill-rule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clip-rule="evenodd"/>
              </svg>

              <!-- Status indicator -->
              <span
                :class="[
                  'flex-shrink-0',
                  task.status === 'completed' ? 'text-green-500' :
                  task.status === 'in_progress' ? 'text-blue-500' :
                  task.status === 'failed' ? 'text-red-500' :
                  'text-gray-500'
                ]"
              >
                <svg v-if="task.status === 'completed'" class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"/>
                </svg>
                <svg v-else-if="task.status === 'in_progress'" class="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"/>
                </svg>
                <svg v-else class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <circle cx="12" cy="12" r="10" stroke-width="2"/>
                </svg>
              </span>

              <!-- Task info -->
              <div class="flex-1 min-w-0">
                <div class="flex items-center gap-2">
                  <span
                    :class="[
                      'text-sm',
                      task.status === 'completed' ? 'text-gray-500' :
                      task.status === 'in_progress' ? 'text-gray-100' :
                      'text-gray-400'
                    ]"
                  >
                    {{ task.description }}
                  </span>
                </div>
              </div>

              <!-- Agent badge -->
              <span
                v-if="task.agent_type"
                class="text-xs bg-gray-800 text-gray-300 px-2 py-1 rounded flex items-center gap-1"
              >
                <span>{{ agentIcons[task.agent_type] || '🤖' }}</span>
                {{ agentLabels[task.agent_type] || task.agent_type }}
              </span>

              <!-- Time elapsed -->
              <span v-if="task.status === 'in_progress'" class="text-xs text-blue-400 font-mono">
                {{ getElapsedTime(task.id) }}
              </span>
            </div>

            <!-- Expanded task details -->
            <Transition name="expand">
              <div v-if="selectedTaskId === task.id" class="px-6 pb-4 pl-12">
                <!-- Agent progress steps -->
                <div v-if="getTaskAgent(task)" class="mt-2 space-y-2">
                  <div class="text-xs text-gray-500 uppercase tracking-wider mb-2">
                    Agent Progress
                  </div>

                  <!-- Progress steps in terminal style -->
                  <div class="bg-gray-950 rounded-lg p-3 font-mono text-xs space-y-1 max-h-40 overflow-y-auto">
                    <div
                      v-for="(step, idx) in getAgentSteps(getTaskAgent(task)?.id || '')"
                      :key="idx"
                      class="flex items-start gap-2"
                    >
                      <span class="text-green-500">$</span>
                      <span class="text-gray-400">{{ step }}</span>
                    </div>

                    <!-- Current step with blinking cursor -->
                    <div v-if="getCurrentStep(getTaskAgent(task)?.id || '')" class="flex items-start gap-2">
                      <span class="text-blue-400">></span>
                      <span class="text-gray-200">
                        {{ getCurrentStep(getTaskAgent(task)?.id || '') }}
                        <span class="animate-pulse">▊</span>
                      </span>
                    </div>

                    <!-- Empty state -->
                    <div v-if="!getAgentSteps(getTaskAgent(task)?.id || '').length && !getCurrentStep(getTaskAgent(task)?.id || '')" class="text-gray-600">
                      Waiting for agent output...
                    </div>
                  </div>
                </div>

                <!-- No agent assigned yet -->
                <div v-else class="text-xs text-gray-500 mt-2">
                  Waiting to be assigned to an agent...
                </div>
              </div>
            </Transition>
          </div>
        </div>

        <!-- Empty state -->
        <div v-if="store.tasks.length === 0" class="px-6 py-8 text-center">
          <div class="text-gray-600 text-sm">No tasks yet</div>
          <div class="text-gray-500 text-xs mt-1">Tasks will appear here as the advisor works</div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.slide-enter-active,
.slide-leave-active {
  transition: all 0.2s ease;
}
.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  max-height: 0;
}

.expand-enter-active,
.expand-leave-active {
  transition: all 0.15s ease;
}
.expand-enter-from,
.expand-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
