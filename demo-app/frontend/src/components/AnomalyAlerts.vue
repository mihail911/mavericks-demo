<script setup>
defineProps({
  anomalies: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['dismiss'])

const formatDate = (date) => {
  return new Date(date).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric'
  })
}
</script>

<template>
  <div v-if="anomalies.length > 0" class="space-y-3">
    <h2 class="text-lg font-semibold text-gray-900 flex items-center gap-2">
      <svg class="w-5 h-5 text-red-500" fill="currentColor" viewBox="0 0 20 20">
        <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
      </svg>
      Anomaly Alerts ({{ anomalies.length }})
    </h2>

    <div class="grid gap-3">
      <div
        v-for="anomaly in anomalies"
        :key="anomaly.id"
        class="bg-red-50 border border-red-200 rounded-lg p-4 flex items-start justify-between"
      >
        <div class="flex items-start gap-3">
          <div class="flex-shrink-0 w-10 h-10 bg-red-100 rounded-full flex items-center justify-center">
            <svg class="w-5 h-5 text-red-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
          </div>
          <div>
            <p class="font-medium text-gray-900">{{ anomaly.description }}</p>
            <p class="text-sm text-gray-600 mt-1">
              <span class="font-semibold text-red-600">${{ anomaly.amount.toFixed(2) }}</span>
              on {{ formatDate(anomaly.date) }}
            </p>
            <p class="text-sm text-red-600 mt-2">{{ anomaly.anomaly_reason }}</p>
          </div>
        </div>
        <button
          @click="emit('dismiss', anomaly.id)"
          class="text-gray-400 hover:text-gray-600 transition-colors"
        >
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>
  </div>
</template>
