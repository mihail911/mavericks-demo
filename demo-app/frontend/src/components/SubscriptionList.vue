<script setup>
import { computed } from 'vue'

const props = defineProps({
  subscriptions: {
    type: Array,
    default: () => []
  }
})

const totalMonthly = computed(() => {
  return props.subscriptions.reduce((sum, s) => sum + s.monthly_cost, 0)
})

const totalAnnual = computed(() => {
  return props.subscriptions.reduce((sum, s) => sum + s.annual_cost, 0)
})

const frequencyIcon = (frequency) => {
  const icons = {
    'Weekly': '📅',
    'Bi-weekly': '📆',
    'Monthly': '🗓️',
    'Annual': '📋'
  }
  return icons[frequency] || '📅'
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <div class="flex justify-between items-start mb-6">
      <div>
        <h2 class="text-xl font-semibold text-gray-900">Detected Subscriptions</h2>
        <p class="text-sm text-gray-500 mt-1">Recurring charges identified from your transactions</p>
      </div>
      <div class="text-right">
        <p class="text-2xl font-bold text-gray-900">${{ totalMonthly.toFixed(2) }}<span class="text-sm font-normal text-gray-500">/mo</span></p>
        <p class="text-sm text-gray-500">${{ totalAnnual.toFixed(2) }}/year</p>
      </div>
    </div>

    <div v-if="subscriptions.length === 0" class="text-center py-8 text-gray-400">
      No recurring subscriptions detected
    </div>

    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div
        v-for="sub in subscriptions"
        :key="sub.merchant"
        class="border rounded-lg p-4 hover:shadow-md transition-shadow"
      >
        <div class="flex justify-between items-start">
          <div>
            <h3 class="font-medium text-gray-900">{{ sub.merchant }}</h3>
            <p class="text-sm text-gray-500 mt-1">
              {{ frequencyIcon(sub.frequency) }} {{ sub.frequency }}
            </p>
          </div>
          <div class="text-right">
            <p class="font-semibold text-gray-900">${{ sub.amount.toFixed(2) }}</p>
            <p class="text-xs text-gray-400">per charge</p>
          </div>
        </div>
        <div class="mt-4 pt-4 border-t flex justify-between text-sm">
          <div>
            <p class="text-gray-500">Monthly</p>
            <p class="font-medium">${{ sub.monthly_cost.toFixed(2) }}</p>
          </div>
          <div class="text-right">
            <p class="text-gray-500">Annual</p>
            <p class="font-medium">${{ sub.annual_cost.toFixed(2) }}</p>
          </div>
        </div>
        <p class="mt-2 text-xs text-gray-400">{{ sub.transaction_count }} occurrences found</p>
      </div>
    </div>
  </div>
</template>
