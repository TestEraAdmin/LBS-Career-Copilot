<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { Splitpanes, Pane } from 'splitpanes'
import 'splitpanes/dist/splitpanes.css'
import { useOrchestratorStore } from './stores/orchestratorStore'
import AgentSidebar from './components/AgentSidebar.vue'
import Canvas from './components/Canvas.vue'
import OrchestratorUpdates from './components/OrchestratorUpdates.vue'
import TaskTracker from './components/TaskTracker.vue'
import CommandPalette from './components/CommandPalette.vue'
import PlanMode from './components/PlanMode.vue'
import MeetAgents from './components/MeetAgents.vue'

const store = useOrchestratorStore()
const meetAgentsRef = ref<InstanceType<typeof MeetAgents> | null>(null)

// Panel state
const leftPanelCollapsed = ref(false)
const rightPanelCollapsed = ref(false)

// Panel sizes (percentages)
const panelSizes = ref({
  left: 15,
  center: 55,
  right: 30
})

// Store sizes before collapse for restoration
const savedSizes = ref({
  left: 15,
  right: 30
})

// Load saved panel state from localStorage
function loadPanelState() {
  const saved = localStorage.getItem('lbs-panel-state')
  if (saved) {
    try {
      const state = JSON.parse(saved)
      panelSizes.value = state.sizes || panelSizes.value
      leftPanelCollapsed.value = state.leftCollapsed || false
      rightPanelCollapsed.value = state.rightCollapsed || false
      savedSizes.value = state.savedSizes || savedSizes.value
    } catch (e) {
      console.error('Failed to load panel state:', e)
    }
  }
}

// Save panel state to localStorage
function savePanelState() {
  const state = {
    sizes: panelSizes.value,
    leftCollapsed: leftPanelCollapsed.value,
    rightCollapsed: rightPanelCollapsed.value,
    savedSizes: savedSizes.value
  }
  localStorage.setItem('lbs-panel-state', JSON.stringify(state))
}

// Handle panel resize
function onResize(panes: { size: number }[]) {
  if (panes.length === 3) {
    panelSizes.value = {
      left: panes[0].size,
      center: panes[1].size,
      right: panes[2].size
    }
    // Update saved sizes if not collapsed
    if (!leftPanelCollapsed.value && panes[0].size > 3) {
      savedSizes.value.left = panes[0].size
    }
    if (!rightPanelCollapsed.value && panes[2].size > 3) {
      savedSizes.value.right = panes[2].size
    }
    savePanelState()
  }
}

// Toggle left panel collapse
function toggleLeftPanel() {
  leftPanelCollapsed.value = !leftPanelCollapsed.value
  if (leftPanelCollapsed.value) {
    // Collapse: save current size and minimize
    savedSizes.value.left = panelSizes.value.left
    const freed = panelSizes.value.left - 3
    panelSizes.value.left = 3
    panelSizes.value.center += freed
  } else {
    // Expand: restore saved size
    const needed = savedSizes.value.left - 3
    panelSizes.value.left = savedSizes.value.left
    panelSizes.value.center -= needed
  }
  savePanelState()
}

// Toggle right panel collapse
function toggleRightPanel() {
  rightPanelCollapsed.value = !rightPanelCollapsed.value
  if (rightPanelCollapsed.value) {
    // Collapse: save current size and minimize
    savedSizes.value.right = panelSizes.value.right
    const freed = panelSizes.value.right - 3
    panelSizes.value.right = 3
    panelSizes.value.center += freed
  } else {
    // Expand: restore saved size
    const needed = savedSizes.value.right - 3
    panelSizes.value.right = savedSizes.value.right
    panelSizes.value.center -= needed
  }
  savePanelState()
}

function openMeetAgents() {
  meetAgentsRef.value?.open()
}

// Keyboard shortcut for plan mode
function handleGlobalKeydown(e: KeyboardEvent) {
  if ((e.metaKey || e.ctrlKey) && e.key === 'p' && !e.shiftKey) {
    e.preventDefault()
    store.togglePlanMode()
  }
  // Toggle left panel with Cmd/Ctrl + [
  if ((e.metaKey || e.ctrlKey) && e.key === '[') {
    e.preventDefault()
    toggleLeftPanel()
  }
  // Toggle right panel with Cmd/Ctrl + ]
  if ((e.metaKey || e.ctrlKey) && e.key === ']') {
    e.preventDefault()
    toggleRightPanel()
  }
}

// Register global keydown
if (typeof window !== 'undefined') {
  window.addEventListener('keydown', handleGlobalKeydown)
}

onMounted(() => {
  loadPanelState()
  store.initialize()
})
</script>

<template>
  <div class="min-h-screen bg-gray-900 text-gray-100">
    <!-- Header -->
    <header class="border-b border-gray-800 px-6 py-4">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-3">
          <!-- Burger Menu for Meet Agents -->
          <button
            @click="openMeetAgents"
            class="p-2 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg transition-colors"
            title="Meet your agents"
          >
            <svg class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
          <!-- LBS Logo -->
          <img
            src="/lbs-logo.jpg"
            alt="LBS Logo"
            class="h-8 w-auto"
          />
          <h1 class="text-xl font-semibold">LBS Career Agent</h1>
          <span class="text-xs bg-blue-600 px-2 py-0.5 rounded">v2.0</span>
        </div>
        <div class="flex items-center gap-4 text-sm text-gray-400">
          <button class="flex items-center gap-2 px-3 py-1.5 bg-gray-800 hover:bg-gray-700 rounded-lg transition-colors">
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
            <span>Ask anything</span>
            <kbd class="px-1.5 py-0.5 text-xs bg-gray-700 rounded">⌘K</kbd>
          </button>
          <button
            @click="store.togglePlanMode()"
            :class="[
              'flex items-center gap-2 px-3 py-1.5 rounded-lg transition-colors',
              store.isPlanMode ? 'bg-blue-600 text-white' : 'bg-gray-800 hover:bg-gray-700'
            ]"
          >
            <svg class="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" />
            </svg>
            <span>Plan</span>
            <kbd class="px-1.5 py-0.5 text-xs bg-gray-700 rounded">⌘P</kbd>
          </button>
          <span v-if="store.isConnected" class="flex items-center gap-1">
            <span class="w-2 h-2 bg-green-500 rounded-full"></span>
            Connected
          </span>
          <span v-else class="flex items-center gap-1">
            <span class="w-2 h-2 bg-red-500 rounded-full"></span>
            Disconnected
          </span>
          <span>Tokens: {{ store.totalTokens.toLocaleString() }}</span>
          <span>Cost: ${{ store.totalCost.toFixed(4) }}</span>
        </div>
      </div>
    </header>

    <!-- Main Content - Resizable 3 Column Layout -->
    <main class="h-[calc(100vh-73px)]">
      <Splitpanes
        class="default-theme h-full"
        @resize="onResize"
      >
        <!-- Left Sidebar - Agents -->
        <Pane
          :size="panelSizes.left"
          :min-size="3"
          :max-size="40"
          class="panel-pane"
        >
          <div class="h-full flex flex-col bg-gray-900 border-r border-gray-800">
            <!-- Collapse button header -->
            <div class="flex items-center justify-between px-3 py-2 border-b border-gray-800">
              <span v-if="!leftPanelCollapsed" class="text-xs font-medium text-gray-400 uppercase tracking-wide">
                Agents
              </span>
              <button
                @click="toggleLeftPanel"
                class="p-1 text-gray-400 hover:text-white hover:bg-gray-700 rounded transition-colors"
                :title="leftPanelCollapsed ? 'Expand panel (⌘[)' : 'Collapse panel (⌘[)'"
              >
                <svg
                  class="w-4 h-4 transition-transform"
                  :class="{ 'rotate-180': leftPanelCollapsed }"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 19l-7-7 7-7m8 14l-7-7 7-7" />
                </svg>
              </button>
            </div>
            <!-- Content -->
            <div v-if="!leftPanelCollapsed" class="flex-1 overflow-hidden">
              <AgentSidebar />
            </div>
            <!-- Collapsed state icon -->
            <div v-else class="flex-1 flex items-center justify-center">
              <div class="writing-mode-vertical text-xs text-gray-500 font-medium tracking-wider">
                AGENTS
              </div>
            </div>
          </div>
        </Pane>

        <!-- Center - Canvas -->
        <Pane
          :size="panelSizes.center"
          :min-size="20"
          class="panel-pane"
        >
          <div class="h-full flex flex-col bg-gray-900 border-r border-gray-800">
            <Canvas />
          </div>
        </Pane>

        <!-- Right - Orchestrator Updates -->
        <Pane
          :size="panelSizes.right"
          :min-size="3"
          :max-size="50"
          class="panel-pane"
        >
          <div class="h-full flex flex-col bg-gray-900">
            <!-- Collapse button header -->
            <div class="flex items-center justify-between px-3 py-2 border-b border-gray-800">
              <button
                @click="toggleRightPanel"
                class="p-1 text-gray-400 hover:text-white hover:bg-gray-700 rounded transition-colors"
                :title="rightPanelCollapsed ? 'Expand panel (⌘])' : 'Collapse panel (⌘])'"
              >
                <svg
                  class="w-4 h-4 transition-transform"
                  :class="{ 'rotate-180': !rightPanelCollapsed }"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 5l7 7-7 7M5 5l7 7-7 7" />
                </svg>
              </button>
              <span v-if="!rightPanelCollapsed" class="text-xs font-medium text-gray-400 uppercase tracking-wide">
                Responses
              </span>
            </div>
            <!-- Content -->
            <div v-if="!rightPanelCollapsed" class="flex-1 overflow-hidden">
              <OrchestratorUpdates />
            </div>
            <!-- Collapsed state icon -->
            <div v-else class="flex-1 flex items-center justify-center">
              <div class="writing-mode-vertical text-xs text-gray-500 font-medium tracking-wider">
                RESPONSES
              </div>
            </div>
          </div>
        </Pane>
      </Splitpanes>
    </main>

    <!-- Task Tracker - Bottom Bar -->
    <footer class="fixed bottom-0 left-0 right-0 border-t border-gray-800 bg-gray-900">
      <TaskTracker />
    </footer>

    <!-- Command Palette -->
    <CommandPalette />

    <!-- Plan Mode -->
    <PlanMode />

    <!-- Meet Agents Modal -->
    <MeetAgents ref="meetAgentsRef" />
  </div>
</template>

<style>
/* Splitpanes custom styling for dark theme */
.splitpanes.default-theme .splitpanes__splitter {
  background-color: #1f2937; /* gray-800 */
  border: none;
}

.splitpanes.default-theme .splitpanes__splitter:before,
.splitpanes.default-theme .splitpanes__splitter:after {
  background-color: #4b5563; /* gray-600 */
}

.splitpanes.default-theme .splitpanes__splitter:hover:before,
.splitpanes.default-theme .splitpanes__splitter:hover:after {
  background-color: #3b82f6; /* blue-500 */
}

.splitpanes--vertical > .splitpanes__splitter {
  width: 4px;
  min-width: 4px;
}

.splitpanes--vertical > .splitpanes__splitter:before,
.splitpanes--vertical > .splitpanes__splitter:after {
  width: 1px;
  height: 30px;
}

/* Panel transitions */
.panel-pane {
  transition: none; /* Disable for smooth resizing */
}

/* Vertical text for collapsed panels */
.writing-mode-vertical {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  transform: rotate(180deg);
}

/* Ensure panels don't overflow */
.splitpanes__pane {
  overflow: hidden;
}
</style>
