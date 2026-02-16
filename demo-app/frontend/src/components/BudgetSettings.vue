<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const emit = defineEmits(['budgets-updated'])

const categories = ref([])
const budgetInputs = ref({})
const isLoading = ref(false)
const isSaving = ref(false)

const categoryColorMap = {
  'Groceries': 'bg-green-100 text-green-800 border-green-200',
  'Dining': 'bg-orange-100 text-orange-800 border-orange-200',
  'Transportation': 'bg-blue-100 text-blue-800 border-blue-200',
  'Entertainment': 'bg-purple-100 text-purple-800 border-purple-200',
  'Utilities': 'bg-yellow-100 text-yellow-800 border-yellow-200',
  'Shopping': 'bg-pink-100 text-pink-800 border-pink-200',
  'Healthcare': 'bg-red-100 text-red-800 border-red-200',
  'Subscriptions': 'bg-indigo-100 text-indigo-800 border-indigo-200',
  'Other': 'bg-gray-100 text-gray-800 border-gray-200'
}

onMounted(async () => {
  isLoading.value = true
  try {
    const [catResponse, budgetResponse] = await Promise.all([
      axios.get('/api/categories'),
      axios.get('/api/budgets')
    ])
    categories.value = catResponse.data

    for (const cat of categories.value) {
      budgetInputs.value[cat.value] = ''
    }

    for (const budget of budgetResponse.data.budgets) {
      budgetInputs.value[budget.category] = budget.monthly_limit.toString()
    }
  } catch (error) {
    console.error('Error loading categories:', error)
  } finally {
    isLoading.value = false
  }
})

const saveBudgets = async () => {
  isSaving.value = true
  try {
    const budgets = []
    for (const [category, value] of Object.entries(budgetInputs.value)) {
      const limit = parseFloat(value)
      if (!isNaN(limit) && limit > 0) {
        budgets.push({ category, monthly_limit: limit })
      }
    }

    const response = await axios.post('/api/budgets', budgets)
    emit('budgets-updated', response.data)
  } catch (error) {
    console.error('Error saving budgets:', error)
  } finally {
    isSaving.value = false
  }
}

const clearBudget = (category) => {
  budgetInputs.value[category] = ''
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-2">Budget Settings</h2>
    <p class="text-sm text-gray-500 mb-6">Set monthly spending limits for each category</p>

    <div v-if="isLoading" class="text-center py-8 text-gray-400">
      Loading categories...
    </div>

    <div v-else class="space-y-4">
      <div
        v-for="cat in categories"
        :key="cat.value"
        class="flex items-center gap-4"
      >
        <div
          class="w-32 px-3 py-1.5 rounded-lg text-sm font-medium border"
          :class="categoryColorMap[cat.value] || 'bg-gray-100 text-gray-800 border-gray-200'"
        >
          {{ cat.name }}
        </div>
        <div class="flex-1 relative">
          <span class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">$</span>
          <input
            v-model="budgetInputs[cat.value]"
            type="number"
            min="0"
            step="10"
            placeholder="No limit"
            class="w-full pl-7 pr-10 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          />
          <button
            v-if="budgetInputs[cat.value]"
            @click="clearBudget(cat.value)"
            class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
          >
            &times;
          </button>
        </div>
      </div>

      <div class="pt-4 border-t">
        <button
          @click="saveBudgets"
          :disabled="isSaving"
          class="w-full py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {{ isSaving ? 'Saving...' : 'Save Budgets' }}
        </button>
      </div>
    </div>
  </div>
</template>
