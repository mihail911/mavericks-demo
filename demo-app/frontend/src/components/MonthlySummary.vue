<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: {
    type: Object,
    default: null
  }
})

const savingsRate = computed(() => {
  if (!props.summary || props.summary.total_income === 0) return 0
  return ((props.summary.net_savings / props.summary.total_income) * 100).toFixed(1)
})

const categoryColorMap = {
  'Groceries': 'bg-green-500',
  'Dining': 'bg-orange-500',
  'Transportation': 'bg-blue-500',
  'Entertainment': 'bg-purple-500',
  'Utilities': 'bg-yellow-500',
  'Shopping': 'bg-pink-500',
  'Healthcare': 'bg-red-500',
  'Subscriptions': 'bg-indigo-500',
  'Other': 'bg-gray-500'
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-6">Monthly Summary</h2>

    <div v-if="summary" class="space-y-6">
      <div class="grid grid-cols-2 gap-4">
        <div class="bg-green-50 rounded-lg p-4">
          <p class="text-sm text-green-600 font-medium">Total Income</p>
          <p class="text-2xl font-bold text-green-700">${{ summary.total_income.toLocaleString() }}</p>
        </div>
        <div class="bg-red-50 rounded-lg p-4">
          <p class="text-sm text-red-600 font-medium">Total Expenses</p>
          <p class="text-2xl font-bold text-red-700">${{ summary.total_expenses.toLocaleString() }}</p>
        </div>
      </div>

      <div class="bg-gray-50 rounded-lg p-4">
        <div class="flex justify-between items-center">
          <div>
            <p class="text-sm text-gray-600 font-medium">Net Savings</p>
            <p
              class="text-2xl font-bold"
              :class="summary.net_savings >= 0 ? 'text-green-700' : 'text-red-700'"
            >
              {{ summary.net_savings >= 0 ? '+' : '' }}${{ summary.net_savings.toLocaleString() }}
            </p>
          </div>
          <div class="text-right">
            <p class="text-sm text-gray-500">Savings Rate</p>
            <p
              class="text-xl font-semibold"
              :class="parseFloat(savingsRate) >= 0 ? 'text-green-600' : 'text-red-600'"
            >
              {{ savingsRate }}%
            </p>
          </div>
        </div>
      </div>

      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">Spending Breakdown</h3>
        <div class="space-y-2">
          <div
            v-for="cat in summary.categories.filter(c => c.category !== 'Income')"
            :key="cat.category"
            class="flex items-center gap-3"
          >
            <div class="w-24 text-sm text-gray-600 truncate">{{ cat.category }}</div>
            <div class="flex-1 bg-gray-100 rounded-full h-3 overflow-hidden">
              <div
                class="h-full rounded-full transition-all duration-500"
                :class="categoryColorMap[cat.category] || 'bg-gray-500'"
                :style="{ width: `${cat.percentage}%` }"
              ></div>
            </div>
            <div class="w-20 text-sm text-right text-gray-700">${{ cat.total.toFixed(0) }}</div>
          </div>
        </div>
      </div>

      <div>
        <h3 class="text-sm font-medium text-gray-700 mb-3">Top Merchants</h3>
        <div class="space-y-2">
          <div
            v-for="(merchant, idx) in summary.top_merchants"
            :key="merchant.name"
            class="flex items-center justify-between py-2 border-b border-gray-100 last:border-0"
          >
            <div class="flex items-center gap-2">
              <span class="text-gray-400 text-sm">{{ idx + 1 }}.</span>
              <span class="text-gray-900">{{ merchant.name }}</span>
            </div>
            <span class="font-medium text-gray-700">${{ merchant.total.toFixed(2) }}</span>
          </div>
        </div>
      </div>

      <div class="text-center text-sm text-gray-400 pt-4 border-t">
        {{ summary.transaction_count }} transactions analyzed
      </div>
    </div>

    <div v-else class="text-center py-8 text-gray-400">
      No data available
    </div>
  </div>
</template>
