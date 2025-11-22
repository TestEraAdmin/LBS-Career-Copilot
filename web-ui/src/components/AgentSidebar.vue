<script setup lang="ts">
import { computed, ref } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'

const store = useOrchestratorStore()

// Track which agents are expanded
const expandedAgents = ref<Set<string>>(new Set())

function toggleAgent(agentId: string) {
  if (expandedAgents.value.has(agentId)) {
    expandedAgents.value.delete(agentId)
  } else {
    expandedAgents.value.add(agentId)
  }
  // Force reactivity
  expandedAgents.value = new Set(expandedAgents.value)
}

function isExpanded(agentId: string): boolean {
  return expandedAgents.value.has(agentId)
}

interface AgentConfig {
  color: string
  bgColor: string
  label: string
  icon: string
}

const agentConfigs: Record<string, AgentConfig> = {
  'resource-scout': {
    color: 'text-cyan-400',
    bgColor: 'bg-cyan-500',
    label: 'Resource Scout',
    icon: '🔍'
  },
  'careersplus': {
    color: 'text-green-400',
    bgColor: 'bg-green-500',
    label: 'CareersPlus',
    icon: '💼'
  },
  'networking': {
    color: 'text-purple-400',
    bgColor: 'bg-purple-500',
    label: 'Networking',
    icon: '🤝'
  },
  'interview-coach': {
    color: 'text-orange-400',
    bgColor: 'bg-orange-500',
    label: 'Interview Coach',
    icon: '🎯'
  },
  'excel-creator': {
    color: 'text-emerald-400',
    bgColor: 'bg-emerald-500',
    label: 'Excel Creator',
    icon: '📊'
  }
}

const sortedAgents = computed(() => {
  // Sort: active first, then by creation time
  return [...store.agents].sort((a, b) => {
    if (a.status === 'in_progress' && b.status !== 'in_progress') return -1
    if (a.status !== 'in_progress' && b.status === 'in_progress') return 1
    return 0
  })
})

const totalCost = computed(() => {
  return store.agents.reduce((sum, agent) => sum + agent.total_cost, 0)
})

const totalTokens = computed(() => {
  return store.agents.reduce((sum, agent) =>
    sum + agent.input_tokens + agent.output_tokens, 0
  )
})

function getAgentConfig(type: string): AgentConfig {
  return agentConfigs[type] || {
    color: 'text-gray-400',
    bgColor: 'bg-gray-500',
    label: type,
    icon: '🤖'
  }
}

function formatCost(cost: number): string {
  if (cost < 0.001) return '<$0.001'
  return `$${cost.toFixed(3)}`
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Summary stats bar -->
    <div v-if="store.agents.length > 0" class="px-3 py-2 border-b border-gray-800/50 flex items-center gap-3 text-xs text-gray-500">
      <span class="flex items-center gap-1">
        <span class="w-1.5 h-1.5 rounded-full bg-green-500"></span>
        {{ store.activeAgents.length }} active
      </span>
      <span>{{ totalTokens.toLocaleString() }} tok</span>
      <span>{{ formatCost(totalCost) }}</span>
    </div>

    <div class="flex-1 overflow-y-auto p-3 space-y-3">
      <!-- Empty state -->
      <div v-if="store.agents.length === 0" class="text-center text-gray-500 py-8">
        <div class="text-3xl mb-2">🤖</div>
        <p class="text-sm">No active agents</p>
        <p class="text-xs mt-1 text-gray-600">
          Agents will appear here when tasks are delegated
        </p>
      </div>

      <!-- Agent cards -->
      <div
        v-for="agent in sortedAgents"
        :key="agent.id"
        :class="[
          'rounded-lg border transition-all',
          agent.status === 'in_progress'
            ? 'bg-gray-800/80 border-gray-600'
            : 'bg-gray-800/40 border-gray-700/50'
        ]"
      >
        <!-- Agent Header (clickable to expand) -->
        <button
          @click="toggleAgent(agent.id)"
          class="w-full p-3 flex items-center gap-3 text-left"
        >
          <!-- Status indicator with pulse -->
          <div class="relative">
            <div
              :class="[
                'w-3 h-3 rounded-full',
                agent.status === 'in_progress' ? getAgentConfig(agent.agent_type).bgColor :
                agent.status === 'completed' ? 'bg-gray-500' :
                agent.status === 'failed' ? 'bg-red-500' :
                'bg-yellow-500'
              ]"
            ></div>
            <!-- Pulse ring for active agents -->
            <div
              v-if="agent.status === 'in_progress'"
              :class="[
                'absolute inset-0 rounded-full animate-ping opacity-75',
                getAgentConfig(agent.agent_type).bgColor
              ]"
            ></div>
          </div>

          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2">
              <span class="text-sm">{{ getAgentConfig(agent.agent_type).icon }}</span>
              <span :class="['font-medium text-sm truncate', getAgentConfig(agent.agent_type).color]">
                {{ getAgentConfig(agent.agent_type).label }}
              </span>
            </div>
          </div>

          <!-- Expand/collapse icon -->
          <svg
            :class="[
              'w-4 h-4 text-gray-500 transition-transform',
              isExpanded(agent.id) ? 'rotate-180' : ''
            ]"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        <!-- Collapsed view: basic info -->
        <div v-if="!isExpanded(agent.id)" class="px-3 pb-3">
          <!-- Task description -->
          <div
            v-if="agent.task_description"
            class="text-xs text-gray-400 line-clamp-1 pl-6"
          >
            {{ agent.task_description }}
          </div>

          <!-- Cost & tokens -->
          <div class="mt-1 flex items-center justify-between text-xs text-gray-500 pl-6">
            <span>{{ (agent.input_tokens + agent.output_tokens).toLocaleString() }} tokens</span>
            <span
              :class="[
                'px-1.5 py-0.5 rounded',
                agent.status === 'in_progress' ? 'bg-blue-500/20 text-blue-400' :
                agent.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                agent.status === 'failed' ? 'bg-red-500/20 text-red-400' :
                'bg-yellow-500/20 text-yellow-400'
              ]"
            >
              {{ agent.status === 'in_progress' ? 'running' : agent.status }}
            </span>
          </div>
        </div>

        <!-- Expanded view: detailed info -->
        <div v-if="isExpanded(agent.id)" class="px-3 pb-3 border-t border-gray-700/50 space-y-3">
          <!-- Task description -->
          <div v-if="agent.task_description" class="pt-3">
            <div class="text-xs font-medium text-gray-500 mb-1">Task</div>
            <div class="text-xs text-gray-300">{{ agent.task_description }}</div>
          </div>

          <!-- Thought block (agent's current thinking) -->
          <div v-if="agent.status === 'in_progress' && store.agentProgress[agent.id]">
            <div class="text-xs font-medium text-gray-500 mb-1">Thinking</div>
            <div class="text-xs text-gray-400 font-mono bg-gray-900 rounded p-2">
              {{ store.agentProgress[agent.id] }}
            </div>
          </div>

          <!-- Progress bar for active agents -->
          <div v-if="agent.status === 'in_progress'">
            <div class="text-xs font-medium text-gray-500 mb-1">Progress</div>
            <div class="h-1.5 bg-gray-700 rounded-full overflow-hidden">
              <div
                :class="[
                  'h-full rounded-full animate-pulse',
                  getAgentConfig(agent.agent_type).bgColor
                ]"
                style="width: 60%"
              ></div>
            </div>
          </div>

          <!-- Stats -->
          <div class="grid grid-cols-2 gap-2 text-xs">
            <div class="bg-gray-900 rounded p-2">
              <div class="text-gray-500">Tokens</div>
              <div class="text-gray-300 font-medium">{{ (agent.input_tokens + agent.output_tokens).toLocaleString() }}</div>
            </div>
            <div class="bg-gray-900 rounded p-2">
              <div class="text-gray-500">Cost</div>
              <div class="text-gray-300 font-medium">{{ formatCost(agent.total_cost) }}</div>
            </div>
          </div>

          <!-- Status -->
          <div class="flex items-center justify-between">
            <span class="text-xs text-gray-500">Status</span>
            <span
              :class="[
                'text-xs px-2 py-1 rounded',
                agent.status === 'in_progress' ? 'bg-blue-500/20 text-blue-400' :
                agent.status === 'completed' ? 'bg-green-500/20 text-green-400' :
                agent.status === 'failed' ? 'bg-red-500/20 text-red-400' :
                'bg-yellow-500/20 text-yellow-400'
              ]"
            >
              {{ agent.status === 'in_progress' ? 'Running' : agent.status.charAt(0).toUpperCase() + agent.status.slice(1) }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Activity Timeline -->
    <div v-if="store.actionHistory.length > 0" class="border-t border-gray-800">
      <div class="p-3 border-b border-gray-800">
        <h3 class="text-xs font-semibold text-gray-400 uppercase tracking-wider">
          Activity
        </h3>
      </div>
      <div class="p-3 space-y-2 max-h-48 overflow-y-auto">
        <div
          v-for="(action, index) in store.actionHistory.slice(-8)"
          :key="action.timestamp"
          :class="[
            'flex items-start gap-2 py-1.5 px-2 rounded text-xs',
            index === store.actionHistory.slice(-8).length - 1
              ? 'bg-blue-500/10 border border-blue-500/30'
              : 'text-gray-400'
          ]"
        >
          <div class="mt-1">
            <div
              :class="[
                'w-1.5 h-1.5 rounded-full',
                index === store.actionHistory.slice(-8).length - 1
                  ? 'bg-blue-500 animate-pulse'
                  : 'bg-gray-600'
              ]"
            />
          </div>
          <div
            :class="[
              'flex-1 min-w-0 truncate',
              index === store.actionHistory.slice(-8).length - 1
                ? 'text-gray-200'
                : 'text-gray-400'
            ]"
          >
            {{ action.text }}
          </div>
        </div>
      </div>
    </div>

    <!-- Footer with model info -->
    <div class="p-3 border-t border-gray-800 text-xs text-gray-500">
      <div class="flex items-center justify-between">
        <span>Orchestrator: Sonnet 4.5</span>
        <span
          :class="store.isConnected ? 'text-green-400' : 'text-red-400'"
        >
          {{ store.isConnected ? '●' : '○' }}
        </span>
      </div>
    </div>
  </div>
</template>
