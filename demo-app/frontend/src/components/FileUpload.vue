<script setup>
import { ref } from 'vue'
import axios from 'axios'

const emit = defineEmits(['data-loaded'])

const isDragging = ref(false)
const isUploading = ref(false)
const uploadProgress = ref(0)
const error = ref(null)

const handleDragOver = (e) => {
  e.preventDefault()
  isDragging.value = true
}

const handleDragLeave = () => {
  isDragging.value = false
}

const handleDrop = (e) => {
  e.preventDefault()
  isDragging.value = false
  const files = e.dataTransfer.files
  if (files.length > 0) {
    uploadFile(files[0])
  }
}

const handleFileSelect = (e) => {
  const files = e.target.files
  if (files.length > 0) {
    uploadFile(files[0])
  }
}

const uploadFile = async (file) => {
  if (!file.name.endsWith('.csv')) {
    error.value = 'Please upload a CSV file'
    return
  }

  error.value = null
  isUploading.value = true
  uploadProgress.value = 0

  const formData = new FormData()
  formData.append('file', file)

  try {
    const response = await axios.post('/api/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        uploadProgress.value = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        )
      }
    })
    emit('data-loaded', response.data)
  } catch (err) {
    error.value = err.response?.data?.detail || 'Error uploading file'
  } finally {
    isUploading.value = false
  }
}
</script>

<template>
  <div
    class="border-2 border-dashed rounded-xl p-8 text-center transition-colors"
    :class="{
      'border-blue-500 bg-blue-50': isDragging,
      'border-gray-300 bg-white hover:border-gray-400': !isDragging
    }"
    @dragover="handleDragOver"
    @dragleave="handleDragLeave"
    @drop="handleDrop"
  >
    <div v-if="isUploading" class="space-y-4">
      <div class="w-16 h-16 mx-auto">
        <svg class="animate-spin text-blue-500" viewBox="0 0 24 24" fill="none">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
      </div>
      <div class="w-full max-w-xs mx-auto bg-gray-200 rounded-full h-2">
        <div
          class="bg-blue-500 h-2 rounded-full transition-all duration-300"
          :style="{ width: `${uploadProgress}%` }"
        ></div>
      </div>
      <p class="text-gray-600">Uploading... {{ uploadProgress }}%</p>
    </div>

    <div v-else>
      <svg class="w-16 h-16 mx-auto text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
      </svg>
      <p class="mt-4 text-lg text-gray-600">Drag and drop your CSV file here</p>
      <p class="mt-1 text-sm text-gray-400">or</p>
      <label class="mt-4 inline-block">
        <span class="px-6 py-2 bg-blue-500 text-white rounded-lg cursor-pointer hover:bg-blue-600 transition-colors">
          Browse Files
        </span>
        <input type="file" class="hidden" accept=".csv" @change="handleFileSelect" />
      </label>
    </div>

    <p v-if="error" class="mt-4 text-red-500">{{ error }}</p>
  </div>
</template>
