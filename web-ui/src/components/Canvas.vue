<script setup lang="ts">
import { ref, computed } from 'vue'
import { useOrchestratorStore } from '@/stores/orchestratorStore'
import CanvasCard from './CanvasCard.vue'
import CanvasModal from './CanvasModal.vue'

const store = useOrchestratorStore()

const filter = ref<string>('all')
const search = ref('')
const selectedItem = ref<any>(null)
const isModalOpen = ref(false)

const categories = [
  { key: 'all', label: 'All' },
  { key: 'excel_file', label: 'Excel Files' },
  { key: 'document', label: 'Documents' },
  { key: 'search_results', label: 'Searches' },
  { key: 'checklist', label: 'Checklists' },
  { key: 'message_draft', label: 'Drafts' }
]

const filteredItems = computed(() => {
  let items = [...store.canvasItems]

  // Filter by category
  if (filter.value !== 'all') {
    items = items.filter(item => item.type === filter.value)
  }

  // Filter by search
  if (search.value) {
    const query = search.value.toLowerCase()
    items = items.filter(item =>
      item.title.toLowerCase().includes(query) ||
      item.content.toLowerCase().includes(query) ||
      item.tags.some(tag => tag.toLowerCase().includes(query))
    )
  }

  // Sort: pinned first, then by date
  items.sort((a, b) => {
    if (a.pinned && !b.pinned) return -1
    if (!a.pinned && b.pinned) return 1
    return new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
  })

  return items
})

function openItem(item: any) {
  selectedItem.value = item
  isModalOpen.value = true
}

function closeModal() {
  isModalOpen.value = false
  selectedItem.value = null
}

async function togglePin(item: any) {
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'

  try {
    await fetch(`${baseUrl}/canvas/${item.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pinned: !item.pinned })
    })

    // Update local state
    const idx = store.canvasItems.findIndex(i => i.id === item.id)
    if (idx !== -1) {
      store.canvasItems[idx].pinned = !item.pinned
    }
  } catch (error) {
    console.error('Failed to toggle pin:', error)
  }
}

async function deleteItem(item: any) {
  if (!confirm(`Delete "${item.title}"?`)) return

  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'

  try {
    await fetch(`${baseUrl}/canvas/${item.id}`, {
      method: 'DELETE'
    })

    // Update local state
    const idx = store.canvasItems.findIndex(i => i.id === item.id)
    if (idx !== -1) {
      store.canvasItems.splice(idx, 1)
    }

    // Close modal if this item was selected
    if (selectedItem.value?.id === item.id) {
      closeModal()
    }
  } catch (error) {
    console.error('Failed to delete item:', error)
  }
}

async function saveItem(updates: any) {
  if (!selectedItem.value) return

  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:9403'

  try {
    const response = await fetch(`${baseUrl}/canvas/${selectedItem.value.id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(updates)
    })

    if (response.ok) {
      const data = await response.json()

      // Update local state
      const idx = store.canvasItems.findIndex(i => i.id === selectedItem.value.id)
      if (idx !== -1) {
        store.canvasItems[idx] = data.item
      }

      selectedItem.value = data.item
    }
  } catch (error) {
    console.error('Failed to save item:', error)
  }
}

function exportItem(format: 'md' | 'txt' | 'json') {
  if (!selectedItem.value) return

  let content: string
  let filename: string
  let mimeType: string

  const item = selectedItem.value

  switch (format) {
    case 'md':
      content = `# ${item.title}\n\n${item.content}\n\n---\n*Tags: ${item.tags.join(', ')}*\n*Created: ${new Date(item.created_at).toLocaleString()}*`
      filename = `${item.title.replace(/\s+/g, '-').toLowerCase()}.md`
      mimeType = 'text/markdown'
      break
    case 'txt':
      content = `${item.title}\n${'='.repeat(item.title.length)}\n\n${item.content}`
      filename = `${item.title.replace(/\s+/g, '-').toLowerCase()}.txt`
      mimeType = 'text/plain'
      break
    case 'json':
      content = JSON.stringify(item, null, 2)
      filename = `${item.title.replace(/\s+/g, '-').toLowerCase()}.json`
      mimeType = 'application/json'
      break
  }

  // Download file
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}
</script>

<template>
  <div class="flex flex-col h-full">
    <!-- Header -->
    <div class="p-4 border-b border-gray-800">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-sm font-semibold text-gray-400 uppercase tracking-wider">
          Canvas
        </h2>
        <span class="text-xs text-gray-500">
          {{ filteredItems.length }} {{ filteredItems.length === 1 ? 'item' : 'items' }}
        </span>
      </div>

      <!-- Category filters -->
      <div class="flex gap-1 mb-3 overflow-x-auto pb-1">
        <button
          v-for="cat in categories"
          :key="cat.key"
          @click="filter = cat.key"
          :class="[
            'px-2 py-1 text-xs rounded transition-colors whitespace-nowrap',
            filter === cat.key
              ? 'bg-blue-600 text-white'
              : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
          ]"
        >
          {{ cat.label }}
        </button>
      </div>

      <!-- Search -->
      <div class="relative">
        <input
          v-model="search"
          type="text"
          placeholder="Search canvas..."
          class="w-full bg-gray-800 border border-gray-700 rounded px-3 py-2 pl-8 text-sm focus:outline-none focus:border-blue-500"
        />
        <svg
          class="absolute left-2.5 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
      </div>
    </div>

    <!-- Canvas grid -->
    <div class="flex-1 overflow-y-auto p-4">
      <!-- Empty state -->
      <div v-if="filteredItems.length === 0" class="text-center text-gray-500 py-12">
        <div class="text-4xl mb-3">📋</div>
        <p class="text-sm font-medium">No canvas items</p>
        <p class="text-xs mt-1">
          {{ search || filter !== 'all' ? 'Try adjusting your filters' : 'Items created by agents will appear here' }}
        </p>
      </div>

      <!-- Items grid -->
      <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <CanvasCard
          v-for="item in filteredItems"
          :key="item.id"
          :item="item"
          @click="openItem(item)"
          @pin="togglePin(item)"
          @delete="deleteItem(item)"
          @export="() => { selectedItem = item; exportItem('md') }"
        />
      </div>
    </div>

    <!-- Modal -->
    <CanvasModal
      :item="selectedItem"
      :is-open="isModalOpen"
      @close="closeModal"
      @save="saveItem"
      @export="exportItem"
      @delete="() => deleteItem(selectedItem)"
    />
  </div>
</template>
