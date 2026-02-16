<script setup>
import { computed } from 'vue'

const props = defineProps({
  budgetSummary: {
    type: Object,
    default: null
  }
})

const categoryColorMap = {
  'Groceries': { bar: 'bg-green-500', bg: 'bg-green-100' },
  'Dining': { bar: 'bg-orange-500', bg: 'bg-orange-100' },
  'Transportation': { bar: 'bg-blue-500', bg: 'bg-blue-100' },
  'Entertainment': { bar: 'bg-purple-500', bg: 'bg-purple-100' },
  'Utilities': { bar: 'bg-yellow-500', bg: 'bg-yellow-100' },
  'Shopping': { bar: 'bg-pink-500', bg: 'bg-pink-100' },
  'Healthcare': { bar: 'bg-red-500', bg: 'bg-red-100' },
  'Subscriptions': { bar: 'bg-indigo-500', bg: 'bg-indigo-100' },
  'Other': { bar: 'bg-gray-500', bg: 'bg-gray-100' }
}

const getBarColor = (budget) => {
  if (budget.is_over_budget) return 'bg-red-500'
  if (budget.percentage_used >= 80) return 'bg-amber-500'
  return categoryColorMap[budget.category]?.bar || 'bg-gray-500'
}

const getBgColor = (budget) => {
  if (budget.is_over_budget) return 'bg-red-100'
  return categoryColorMap[budget.category]?.bg || 'bg-gray-100'
}

const overallPercentage = computed(() => {
  if (!props.budgetSummary || props.budgetSummary.total_budgeted === 0) return 0
  return Math.min((props.budgetSummary.total_spent / props.budgetSummary.total_budgeted) * 100, 100)
})

const overBudgetCount = computed(() => {
  if (!props.budgetSummary) return 0
  return props.budgetSummary.budgets.filter(b => b.is_over_budget).length
})
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-2">Budget Tracker</h2>
    <p class="text-sm text-gray-500 mb-6">Track your spending against your budgets</p>

    <div v-if="!budgetSummary || budgetSummary.budgets.length === 0" class="text-center py-8">
      <div class="text-gray-400 mb-2">
        <svg class="w-12 h-12 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
        </svg>
      </div>
      <p class="text-gray-500">No budgets set yet</p>
      <p class="text-sm text-gray-400 mt-1">Set budgets above to start tracking</p>
    </div>

    <div v-else class="space-y-6">
      <div class="bg-gray-50 rounded-lg p-4">
        <div class="flex justify-between items-center mb-3">
          <div>
            <p class="text-sm text-gray-600 font-medium">Overall Budget</p>
            <p class="text-lg font-semibold text-gray-900">
              ${{ budgetSummary.total_spent.toLocaleString() }}
              <span class="text-gray-400 font-normal">/ ${{ budgetSummary.total_budgeted.toLocaleString() }}</span>
            </p>
          </div>
          <div class="text-right">
            <p
              class="text-2xl font-bold"
              :class="budgetSummary.total_remaining >= 0 ? 'text-green-600' : 'text-red-600'"
            >
              {{ budgetSummary.total_remaining >= 0 ? '$' : '-$' }}{{ Math.abs(budgetSummary.total_remaining).toLocaleString() }}
            </p>
            <p class="text-sm text-gray-500">{{ budgetSummary.total_remaining >= 0 ? 'remaining' : 'over budget' }}</p>
          </div>
        </div>
        <div class="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
          <div
            class="h-full rounded-full transition-all duration-500"
            :class="budgetSummary.total_remaining < 0 ? 'bg-red-500' : overallPercentage >= 80 ? 'bg-amber-500' : 'bg-green-500'"
            :style="{ width: `${overallPercentage}%` }"
          ></div>
        </div>
      </div>

      <div v-if="overBudgetCount > 0" class="bg-red-50 border border-red-200 rounded-lg p-4">
        <div class="flex items-center gap-2 text-red-700">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <span class="font-medium">{{ overBudgetCount }} {{ overBudgetCount === 1 ? 'category is' : 'categories are' }} over budget</span>
        </div>
      </div>

      <div class="space-y-4">
        <div
          v-for="budget in budgetSummary.budgets"
          :key="budget.category"
          class="border rounded-lg p-4"
          :class="budget.is_over_budget ? 'border-red-200 bg-red-50' : 'border-gray-100'"
        >
          <div class="flex justify-between items-center mb-2">
            <span class="font-medium text-gray-900">{{ budget.category }}</span>
            <span
              class="text-sm font-medium"
              :class="budget.is_over_budget ? 'text-red-600' : budget.percentage_used >= 80 ? 'text-amber-600' : 'text-green-600'"
            >
              {{ budget.percentage_used.toFixed(0) }}%
            </span>
          </div>

          <div
            class="w-full rounded-full h-2.5 overflow-hidden mb-2"
            :class="getBgColor(budget)"
          >
            <div
              class="h-full rounded-full transition-all duration-500"
              :class="getBarColor(budget)"
              :style="{ width: `${Math.min(budget.percentage_used, 100)}%` }"
            ></div>
          </div>

          <div class="flex justify-between text-sm">
            <span class="text-gray-600">
              ${{ budget.spent.toLocaleString() }} spent
            </span>
            <span :class="budget.is_over_budget ? 'text-red-600 font-medium' : 'text-gray-500'">
              {{ budget.is_over_budget ? '-$' : '$' }}{{ Math.abs(budget.remaining).toLocaleString() }}
              {{ budget.is_over_budget ? 'over' : 'left' }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
