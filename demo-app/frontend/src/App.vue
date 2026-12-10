<script setup>
import { ref } from 'vue'
import axios from 'axios'
import FileUpload from './components/FileUpload.vue'
import TransactionTable from './components/TransactionTable.vue'
import CategoryChart from './components/CategoryChart.vue'
import CategoryTrendChart from './components/CategoryTrendChart.vue'
import SubscriptionList from './components/SubscriptionList.vue'
import AnomalyAlerts from './components/AnomalyAlerts.vue'
import MonthlySummary from './components/MonthlySummary.vue'
import BudgetSettings from './components/BudgetSettings.vue'
import BudgetTracker from './components/BudgetTracker.vue'

const transactions = ref([])
const summary = ref(null)
const subscriptions = ref([])
const anomalies = ref([])
const budgetSummary = ref(null)
const isLoaded = ref(false)

const loadBudgets = async () => {
  try {
    const response = await axios.get('/api/budgets')
    budgetSummary.value = response.data
  } catch (error) {
    console.error('Error loading budgets:', error)
  }
}

const handleDataLoaded = async (data) => {
  transactions.value = data.transactions
  summary.value = data.summary
  subscriptions.value = data.subscriptions
  anomalies.value = data.anomalies
  isLoaded.value = true
  await loadBudgets()
}

const handleBudgetsUpdated = (data) => {
  budgetSummary.value = data
}

const dismissAnomaly = (id) => {
  anomalies.value = anomalies.value.filter(a => a.id !== id)
}
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-white shadow-sm">
      <div class="max-w-7xl mx-auto px-4 py-6">
        <h1 class="text-3xl font-bold text-gray-900">Personal Finance Categorizer</h1>
        <p class="mt-1 text-gray-500">Upload your transactions to analyze spending patterns</p>
      </div>
    </header>

    <main class="max-w-7xl mx-auto px-4 py-8">
      <FileUpload @data-loaded="handleDataLoaded" />

      <div v-if="isLoaded" class="mt-8 space-y-8">
        <AnomalyAlerts :anomalies="anomalies" @dismiss="dismissAnomaly" />

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <MonthlySummary :summary="summary" />
          <CategoryChart :categories="summary?.categories || []" />
        </div>

        <CategoryTrendChart :transactions="transactions" />

        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <BudgetSettings @budgets-updated="handleBudgetsUpdated" />
          <BudgetTracker :budget-summary="budgetSummary" />
        </div>

        <SubscriptionList :subscriptions="subscriptions" />

        <TransactionTable :transactions="transactions" />
      </div>
    </main>
  </div>
</template>
