<script setup lang="ts">
import { computed } from 'vue'

interface CanvasItem {
  id: string
  title: string
  type: string
  content: string
  created_by_agent: string | null
  tags: string[]
  pinned: boolean
  created_at: string
  updated_at: string
}

const props = defineProps<{
  item: CanvasItem
}>()

const emit = defineEmits<{
  (e: 'click'): void
  (e: 'pin'): void
  (e: 'delete'): void
  (e: 'export'): void
}>()

const typeConfig = computed(() => {
  const configs: Record<string, { color: string; icon: string; label: string }> = {
    'excel_file': {
      color: 'bg-emerald-500',
      icon: '📊',
      label: 'Excel File'
    },
    'document': {
      color: 'bg-blue-500',
      icon: '📄',
      label: 'Document'
    },
    'search_results': {
      color: 'bg-green-500',
      icon: '🔍',
      label: 'Search Results'
    },
    'action_log': {
      color: 'bg-yellow-500',
      icon: '📋',
      label: 'Action Log'
    },
    'checklist': {
      color: 'bg-purple-500',
      icon: '✅',
      label: 'Checklist'
    },
    'message_draft': {
      color: 'bg-pink-500',
      icon: '✉️',
      label: 'Message Draft'
    }
  }
  return configs[props.item.type] || { color: 'bg-gray-500', icon: '📎', label: 'Item' }
})

// Parse Excel file info from content
const excelFileInfo = computed(() => {
  if (props.item.type !== 'excel_file') return null
  try {
    return JSON.parse(props.item.content)
  } catch {
    return null
  }
})

// Get the download URL for Excel files
const downloadUrl = computed(() => {
  if (!excelFileInfo.value) return null
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'
  return `${baseUrl}${excelFileInfo.value.file_url}`
})

const agentLabel = computed(() => {
  const labels: Record<string, string> = {
    'resource-scout': 'Resource Scout',
    'careersplus': 'CareersPlus',
    'networking': 'Networking',
    'interview-coach': 'Interview Coach',
    'excel-creator': 'Excel Creator',
    'orchestrator': 'Orchestrator'
  }
  return props.item.created_by_agent
    ? labels[props.item.created_by_agent] || props.item.created_by_agent
    : null
})

const formattedDate = computed(() => {
  const date = new Date(props.item.created_at)
  const now = new Date()
  const diffMs = now.getTime() - date.getTime()
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60))

  if (diffHours < 1) {
    const diffMins = Math.floor(diffMs / (1000 * 60))
    return `${diffMins}m ago`
  } else if (diffHours < 24) {
    return `${diffHours}h ago`
  } else {
    return date.toLocaleDateString()
  }
})

const contentPreview = computed(() => {
  const maxLength = 150
  const content = props.item.content
  if (content.length <= maxLength) return content
  return content.substring(0, maxLength) + '...'
})
</script>

<template>
  <div
    class="card card-hover group relative"
    @click="emit('click')"
  >
    <!-- Pinned indicator -->
    <div v-if="item.pinned" class="absolute -top-1 -right-1">
      <span class="text-yellow-400 text-sm">⭐</span>
    </div>

    <!-- Header -->
    <div class="flex items-start justify-between mb-2">
      <div class="flex items-center gap-2 min-w-0">
        <span
          :class="[
            'w-2 h-2 rounded-full flex-shrink-0',
            typeConfig.color
          ]"
        ></span>
        <span class="font-medium text-sm truncate">{{ item.title }}</span>
      </div>

      <!-- Actions (visible on hover) -->
      <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
        <button
          @click.stop="emit('pin')"
          class="p-1 hover:bg-gray-700 rounded text-xs"
          :title="item.pinned ? 'Unpin' : 'Pin'"
        >
          {{ item.pinned ? '⭐' : '☆' }}
        </button>
        <button
          @click.stop="emit('export')"
          class="p-1 hover:bg-gray-700 rounded text-xs"
          title="Export"
        >
          📤
        </button>
        <button
          @click.stop="emit('delete')"
          class="p-1 hover:bg-gray-700 rounded text-red-400 text-xs"
          title="Delete"
        >
          🗑️
        </button>
      </div>
    </div>

    <!-- Type badge -->
    <div class="flex items-center gap-2 mb-2">
      <span class="text-xs bg-gray-700 text-gray-300 px-1.5 py-0.5 rounded">
        {{ typeConfig.icon }} {{ typeConfig.label }}
      </span>
    </div>

    <!-- Content preview -->
    <div v-if="item.type === 'excel_file' && excelFileInfo" class="mb-3">
      <div class="text-xs text-gray-400 mb-2">
        📥 {{ excelFileInfo.filename }}
      </div>
      <a
        :href="downloadUrl"
        @click.stop
        class="inline-flex items-center gap-1 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white text-xs rounded transition-colors"
        download
      >
        <span>⬇️</span>
        Download Excel
      </a>
    </div>
    <div v-else class="text-xs text-gray-400 line-clamp-3 mb-3 whitespace-pre-wrap">
      {{ contentPreview }}
    </div>

    <!-- Tags -->
    <div v-if="item.tags.length" class="flex flex-wrap gap-1 mb-3">
      <span
        v-for="tag in item.tags.slice(0, 3)"
        :key="tag"
        class="bg-gray-700/50 text-gray-400 px-1.5 py-0.5 rounded text-xs"
      >
        #{{ tag }}
      </span>
      <span
        v-if="item.tags.length > 3"
        class="text-gray-500 text-xs"
      >
        +{{ item.tags.length - 3 }}
      </span>
    </div>

    <!-- Footer -->
    <div class="flex items-center justify-between text-xs text-gray-500 pt-2 border-t border-gray-700/50">
      <span v-if="agentLabel" class="flex items-center gap-1">
        <span class="w-1.5 h-1.5 rounded-full bg-gray-500"></span>
        {{ agentLabel }}
      </span>
      <span v-else></span>
      <span>{{ formattedDate }}</span>
    </div>
  </div>
</template>
