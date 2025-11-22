<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { marked } from 'marked'

// Configure marked for safe rendering
marked.setOptions({
  breaks: true,
  gfm: true
})

// Render markdown to HTML
function renderMarkdown(text: string): string {
  return marked.parse(text) as string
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
  updated_at: string
}

const props = defineProps<{
  item: CanvasItem | null
  isOpen: boolean
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'save', updates: Partial<CanvasItem>): void
  (e: 'export', format: 'md' | 'txt' | 'json'): void
  (e: 'delete'): void
}>()

const isEditing = ref(false)
const editedTitle = ref('')
const editedContent = ref('')
const editedTags = ref('')

// Reset edit state when item changes
watch(() => props.item, (newItem) => {
  if (newItem) {
    editedTitle.value = newItem.title
    editedContent.value = newItem.content
    editedTags.value = newItem.tags.join(', ')
    isEditing.value = false
  }
})

const typeConfig = computed(() => {
  const configs: Record<string, { color: string; icon: string; label: string }> = {
    'document': { color: 'text-blue-400', icon: '📄', label: 'Document' },
    'search_results': { color: 'text-green-400', icon: '🔍', label: 'Search Results' },
    'action_log': { color: 'text-yellow-400', icon: '📋', label: 'Action Log' },
    'checklist': { color: 'text-purple-400', icon: '✅', label: 'Checklist' },
    'message_draft': { color: 'text-pink-400', icon: '✉️', label: 'Message Draft' }
  }
  return props.item ? configs[props.item.type] || { color: 'text-gray-400', icon: '📎', label: 'Item' } : null
})

function handleSave() {
  if (!props.item) return

  const updates: Partial<CanvasItem> = {
    title: editedTitle.value,
    content: editedContent.value,
    tags: editedTags.value.split(',').map(t => t.trim()).filter(t => t)
  }

  emit('save', updates)
  isEditing.value = false
}

function handleCancel() {
  if (props.item) {
    editedTitle.value = props.item.title
    editedContent.value = props.item.content
    editedTags.value = props.item.tags.join(', ')
  }
  isEditing.value = false
}

function copyToClipboard() {
  if (props.item) {
    navigator.clipboard.writeText(props.item.content)
  }
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="isOpen && item"
      class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
      @click.self="emit('close')"
    >
      <div class="bg-gray-800 rounded-lg max-w-3xl w-full max-h-[90vh] flex flex-col">
        <!-- Header -->
        <div class="flex items-center justify-between p-4 border-b border-gray-700">
          <div class="flex items-center gap-3">
            <span v-if="typeConfig" :class="typeConfig.color">
              {{ typeConfig.icon }}
            </span>

            <!-- Title (editable or display) -->
            <input
              v-if="isEditing"
              v-model="editedTitle"
              class="bg-gray-700 border border-gray-600 rounded px-2 py-1 text-lg font-semibold focus:outline-none focus:border-blue-500"
            />
            <h2 v-else class="text-lg font-semibold">{{ item.title }}</h2>
          </div>

          <button
            @click="emit('close')"
            class="text-gray-400 hover:text-white p-1"
          >
            ✕
          </button>
        </div>

        <!-- Metadata bar -->
        <div class="flex items-center justify-between px-4 py-2 bg-gray-700/30 text-xs text-gray-400">
          <div class="flex items-center gap-4">
            <span v-if="typeConfig">{{ typeConfig.label }}</span>
            <span v-if="item.created_by_agent">by {{ item.created_by_agent }}</span>
          </div>
          <div class="flex items-center gap-4">
            <span>Created: {{ new Date(item.created_at).toLocaleString() }}</span>
            <span v-if="item.updated_at !== item.created_at">
              Updated: {{ new Date(item.updated_at).toLocaleString() }}
            </span>
          </div>
        </div>

        <!-- Content -->
        <div class="flex-1 overflow-y-auto p-4">
          <textarea
            v-if="isEditing"
            v-model="editedContent"
            class="w-full h-full min-h-[300px] bg-gray-700 border border-gray-600 rounded p-3 font-mono text-sm focus:outline-none focus:border-blue-500 resize-none"
          ></textarea>
          <div
            v-else
            class="markdown-content text-sm"
            v-html="renderMarkdown(item.content)"
          ></div>
        </div>

        <!-- Tags -->
        <div class="px-4 py-3 border-t border-gray-700">
          <div v-if="isEditing" class="flex items-center gap-2">
            <span class="text-xs text-gray-400">Tags:</span>
            <input
              v-model="editedTags"
              placeholder="tag1, tag2, tag3"
              class="flex-1 bg-gray-700 border border-gray-600 rounded px-2 py-1 text-sm focus:outline-none focus:border-blue-500"
            />
          </div>
          <div v-else-if="item.tags.length" class="flex items-center gap-2">
            <span class="text-xs text-gray-400">Tags:</span>
            <div class="flex flex-wrap gap-1">
              <span
                v-for="tag in item.tags"
                :key="tag"
                class="bg-gray-700 text-gray-300 px-2 py-0.5 rounded text-xs"
              >
                #{{ tag }}
              </span>
            </div>
          </div>
        </div>

        <!-- Actions -->
        <div class="flex items-center justify-between p-4 border-t border-gray-700">
          <div class="flex items-center gap-2">
            <!-- Export dropdown -->
            <div class="relative group">
              <button class="px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded text-sm transition-colors">
                Export ▾
              </button>
              <div class="absolute bottom-full left-0 mb-1 hidden group-hover:block bg-gray-700 rounded shadow-lg py-1 min-w-[100px]">
                <button
                  @click="emit('export', 'md')"
                  class="block w-full text-left px-3 py-1.5 text-sm hover:bg-gray-600"
                >
                  Markdown
                </button>
                <button
                  @click="emit('export', 'txt')"
                  class="block w-full text-left px-3 py-1.5 text-sm hover:bg-gray-600"
                >
                  Text
                </button>
                <button
                  @click="emit('export', 'json')"
                  class="block w-full text-left px-3 py-1.5 text-sm hover:bg-gray-600"
                >
                  JSON
                </button>
              </div>
            </div>

            <button
              @click="copyToClipboard"
              class="px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded text-sm transition-colors"
            >
              Copy
            </button>

            <button
              @click="emit('delete')"
              class="px-3 py-1.5 bg-red-600/20 hover:bg-red-600/40 text-red-400 rounded text-sm transition-colors"
            >
              Delete
            </button>
          </div>

          <div class="flex items-center gap-2">
            <template v-if="isEditing">
              <button
                @click="handleCancel"
                class="px-3 py-1.5 bg-gray-700 hover:bg-gray-600 rounded text-sm transition-colors"
              >
                Cancel
              </button>
              <button
                @click="handleSave"
                class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 rounded text-sm transition-colors"
              >
                Save
              </button>
            </template>
            <button
              v-else
              @click="isEditing = true"
              class="px-3 py-1.5 bg-blue-600 hover:bg-blue-700 rounded text-sm transition-colors"
            >
              Edit
            </button>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.markdown-content :deep(a) {
  color: #60a5fa;
  text-decoration: underline;
  cursor: pointer;
}

.markdown-content :deep(a:hover) {
  color: #93c5fd;
}

.markdown-content :deep(strong) {
  font-weight: 600;
  color: #f3f4f6;
}

.markdown-content :deep(p) {
  margin-bottom: 0.75rem;
}

.markdown-content :deep(p:last-child) {
  margin-bottom: 0;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  margin-left: 1.5rem;
  margin-bottom: 0.75rem;
}

.markdown-content :deep(li) {
  margin-bottom: 0.25rem;
}

.markdown-content :deep(hr) {
  border-color: #374151;
  margin: 1rem 0;
}

.markdown-content :deep(code) {
  background-color: #1f2937;
  padding: 0.125rem 0.375rem;
  border-radius: 0.25rem;
  font-size: 0.875em;
}

.markdown-content :deep(pre) {
  background-color: #1f2937;
  padding: 0.75rem;
  border-radius: 0.375rem;
  overflow-x: auto;
  margin-bottom: 0.75rem;
}

.markdown-content :deep(pre code) {
  background: none;
  padding: 0;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3),
.markdown-content :deep(h4) {
  font-weight: 600;
  margin-bottom: 0.5rem;
  margin-top: 1rem;
  color: #f3f4f6;
}

.markdown-content :deep(h1) {
  font-size: 1.5rem;
}

.markdown-content :deep(h2) {
  font-size: 1.25rem;
}

.markdown-content :deep(h3) {
  font-size: 1.1rem;
}

.markdown-content :deep(table) {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 0.75rem;
}

.markdown-content :deep(th),
.markdown-content :deep(td) {
  border: 1px solid #374151;
  padding: 0.5rem 0.75rem;
  text-align: left;
}

.markdown-content :deep(th) {
  background-color: #1f2937;
  font-weight: 600;
}

.markdown-content :deep(tr:nth-child(even)) {
  background-color: #1f2937/50;
}

.markdown-content :deep(blockquote) {
  border-left: 3px solid #4b5563;
  padding-left: 1rem;
  margin: 0.75rem 0;
  color: #9ca3af;
}
</style>
