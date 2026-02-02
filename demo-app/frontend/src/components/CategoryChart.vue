<script setup>
import { computed } from 'vue'
import { Doughnut } from 'vue-chartjs'
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(ArcElement, Tooltip, Legend)

const props = defineProps({
  categories: {
    type: Array,
    default: () => []
  }
})

const categoryColorMap = {
  'Groceries': '#22c55e',
  'Dining': '#f97316',
  'Transportation': '#3b82f6',
  'Entertainment': '#a855f7',
  'Utilities': '#eab308',
  'Shopping': '#ec4899',
  'Healthcare': '#ef4444',
  'Subscriptions': '#6366f1',
  'Income': '#10b981',
  'Other': '#6b7280'
}

const chartData = computed(() => {
  const expenseCategories = props.categories.filter(c => c.category !== 'Income')
  return {
    labels: expenseCategories.map(c => c.category),
    datasets: [{
      data: expenseCategories.map(c => c.total),
      backgroundColor: expenseCategories.map(c => categoryColorMap[c.category] || '#6b7280'),
      borderWidth: 0,
      hoverOffset: 10
    }]
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'right',
      labels: {
        padding: 15,
        usePointStyle: true,
        pointStyle: 'circle'
      }
    },
    tooltip: {
      callbacks: {
        label: (context) => {
          const value = context.parsed
          const total = context.dataset.data.reduce((a, b) => a + b, 0)
          const percentage = ((value / total) * 100).toFixed(1)
          return `$${value.toFixed(2)} (${percentage}%)`
        }
      }
    }
  },
  cutout: '60%'
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-4">Spending by Category</h2>
    <div class="h-64">
      <Doughnut v-if="categories.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="h-full flex items-center justify-center text-gray-400">
        No data available
      </div>
    </div>
  </div>
</template>
