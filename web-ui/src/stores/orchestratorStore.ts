import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

// Types
interface Agent {
  id: string
  agent_type: string
  status: 'pending' | 'in_progress' | 'completed' | 'failed'
  task_description: string | null
  input_tokens: number
  output_tokens: number
  total_cost: number
}

interface Task {
  id: string
  description: string
  status: 'pending' | 'in_progress' | 'completed' | 'failed'
  agent_type: string | null
  agent_id: string | null
}

interface CanvasItem {
  id: string
  title: string
  type: string
  content: string
  created_by_agent: string | null
  tags: string[]
  pinned: boolean
  created_at: string
}

interface ChatMessage {
  id: string
  sender_type: 'user' | 'orchestrator' | 'agent'
  message: string
  created_at: string
}

export const useOrchestratorStore = defineStore('orchestrator', () => {
  // State
  const sessionId = ref<string | null>(null)
  const agents = ref<Agent[]>([])
  const tasks = ref<Task[]>([])
  const canvasItems = ref<CanvasItem[]>([])
  const chatMessages = ref<ChatMessage[]>([])
  const isConnected = ref(false)
  const isTyping = ref(false)
  const currentThinking = ref<string | null>(null)
  const agentProgress = ref<Record<string, { steps: string[]; currentStep: string }>>({})
  const isPlanMode = ref(false)
  const actionHistory = ref<Array<{ text: string; timestamp: number }>>([])
  const currentAction = ref<string | null>(null)

  // WebSocket connection
  let ws: WebSocket | null = null

  // Computed
  const totalTokens = computed(() => {
    return agents.value.reduce((sum, agent) =>
      sum + agent.input_tokens + agent.output_tokens, 0
    )
  })

  const totalCost = computed(() => {
    return agents.value.reduce((sum, agent) => sum + agent.total_cost, 0)
  })

  const activeAgents = computed(() => {
    return agents.value.filter(a => a.status === 'in_progress')
  })

  const pendingTasks = computed(() => {
    return tasks.value.filter(t => t.status === 'pending')
  })

  const completedTasks = computed(() => {
    return tasks.value.filter(t => t.status === 'completed')
  })

  // Actions
  function initialize() {
    connectWebSocket()
  }

  function connectWebSocket() {
    const wsUrl = import.meta.env.VITE_WS_URL || 'ws://127.0.0.1:9403/ws'

    ws = new WebSocket(wsUrl)

    ws.onopen = () => {
      isConnected.value = true
      console.log('WebSocket connected')
    }

    ws.onclose = () => {
      isConnected.value = false
      console.log('WebSocket disconnected')
      // Attempt reconnection after 3 seconds
      setTimeout(connectWebSocket, 3000)
    }

    ws.onerror = (error) => {
      console.error('WebSocket error:', error)
      isConnected.value = false
    }

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data)
      handleWebSocketMessage(message)
    }
  }

  function handleWebSocketMessage(message: any) {
    switch (message.type) {
      case 'agent_spawned':
        handleAgentSpawned(message.data)
        break
      case 'agent_completed':
        handleAgentCompleted(message.data)
        break
      case 'agent_failed':
        handleAgentFailed(message.data)
        break
      case 'task_created':
        handleTaskCreated(message.data)
        break
      case 'task_updated':
        handleTaskUpdated(message.data)
        break
      case 'canvas_item_created':
        handleCanvasItemCreated(message.data)
        break
      case 'canvas_item_updated':
        handleCanvasItemUpdated(message.data)
        break
      case 'chat_message':
        handleChatMessage(message.data)
        break
      case 'chat_stream':
        handleChatStream(message.data)
        break
      case 'cost_updated':
        handleCostUpdated(message.data)
        break
      case 'thinking':
        handleThinking(message.data)
        break
      case 'agent_progress':
        handleAgentProgress(message.data)
        break
      case 'tool_call':
        handleToolCall(message.data)
        break
      case 'pong':
        // Heartbeat response
        break
      default:
        console.log('Unknown message type:', message.type)
    }
  }

  function handleThinking(data: { thinking: string }) {
    currentThinking.value = data.thinking
    // Add to action history (keep last 10)
    actionHistory.value.push({
      text: data.thinking,
      timestamp: Date.now()
    })
    if (actionHistory.value.length > 10) {
      actionHistory.value.shift()
    }
  }

  function handleAgentProgress(data: { agent_id: string; step: string; details?: string }) {
    if (!agentProgress.value[data.agent_id]) {
      agentProgress.value[data.agent_id] = { steps: [], currentStep: '' }
    }
    agentProgress.value[data.agent_id].currentStep = data.step
    agentProgress.value[data.agent_id].steps.push(data.step)

    // Update agent task description
    const agent = agents.value.find(a => a.id === data.agent_id)
    if (agent) {
      agent.task_description = data.step
    }
  }

  function handleToolCall(data: { tool_name: string; tool_input: any }) {
    currentThinking.value = `Calling ${data.tool_name}...`
  }

  function handleAgentSpawned(data: { agent_id: string; agent_type: string }) {
    agents.value.push({
      id: data.agent_id,
      agent_type: data.agent_type,
      status: 'in_progress',
      task_description: null,
      input_tokens: 0,
      output_tokens: 0,
      total_cost: 0
    })
  }

  function handleAgentCompleted(data: { agent_id: string; result_summary: string }) {
    const agent = agents.value.find(a => a.id === data.agent_id)
    if (agent) {
      agent.status = 'completed'
    }
  }

  function handleAgentFailed(data: { agent_id: string; error: string }) {
    const agent = agents.value.find(a => a.id === data.agent_id)
    if (agent) {
      agent.status = 'failed'
    }
  }

  function handleTaskCreated(data: { task: Task }) {
    tasks.value.push(data.task)
  }

  function handleTaskUpdated(data: { task_id: string; status: string }) {
    const task = tasks.value.find(t => t.id === data.task_id)
    if (task) {
      task.status = data.status as Task['status']
    }
  }

  function handleCanvasItemCreated(data: { item: CanvasItem }) {
    canvasItems.value.unshift(data.item)
  }

  function handleCanvasItemUpdated(data: { item: CanvasItem }) {
    const index = canvasItems.value.findIndex(i => i.id === data.item.id)
    if (index !== -1) {
      canvasItems.value[index] = data.item
    }
  }

  function handleChatMessage(data: { sender: string; message: string }) {
    chatMessages.value.push({
      id: Date.now().toString(),
      sender_type: data.sender as ChatMessage['sender_type'],
      message: data.message,
      created_at: new Date().toISOString()
    })
  }

  function handleChatStream(data: { chunk: string; is_complete: boolean }) {
    // Append chunk to current streaming message
    const lastMessage = chatMessages.value[chatMessages.value.length - 1]
    if (lastMessage && lastMessage.sender_type === 'orchestrator') {
      lastMessage.message += data.chunk
    } else {
      chatMessages.value.push({
        id: Date.now().toString(),
        sender_type: 'orchestrator',
        message: data.chunk,
        created_at: new Date().toISOString()
      })
    }

    if (data.is_complete) {
      isTyping.value = false
    }
  }

  function handleCostUpdated(data: { agent_id: string; tokens: number; cost: number }) {
    const agent = agents.value.find(a => a.id === data.agent_id)
    if (agent) {
      agent.input_tokens = data.tokens
      agent.total_cost = data.cost
    }
  }

  async function sendMessage(message: string) {
    if (!sessionId.value) {
      console.error('No active session')
      return
    }

    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'

    try {
      const response = await fetch(`${baseUrl}/sessions/${sessionId.value}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message })
      })

      if (!response.ok) {
        throw new Error('Failed to send message')
      }

      isTyping.value = true
    } catch (error) {
      console.error('Error sending message:', error)
    }
  }

  async function createSession(studentId: string) {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'

    try {
      const response = await fetch(`${baseUrl}/sessions`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ student_id: studentId })
      })

      if (!response.ok) {
        throw new Error('Failed to create session')
      }

      const data = await response.json()
      sessionId.value = data.session.id
      return data.session
    } catch (error) {
      console.error('Error creating session:', error)
      return null
    }
  }

  function togglePlanMode() {
    isPlanMode.value = !isPlanMode.value
  }

  function clearThinking() {
    currentThinking.value = null
  }

  return {
    // State
    sessionId,
    agents,
    tasks,
    canvasItems,
    chatMessages,
    isConnected,
    isTyping,
    currentThinking,
    agentProgress,
    isPlanMode,
    actionHistory,
    currentAction,

    // Computed
    totalTokens,
    totalCost,
    activeAgents,
    pendingTasks,
    completedTasks,

    // Actions
    initialize,
    sendMessage,
    createSession,
    togglePlanMode,
    clearThinking
  }
})
