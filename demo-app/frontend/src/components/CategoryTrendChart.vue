<script setup>
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend)

const props = defineProps({
  transactions: {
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

const chartSeries = computed(() => {
  const monthTotals = new Map()
  const categoryOrder = []

  for (const txn of props.transactions) {
    if (txn.amount <= 0 || txn.category === 'Income') continue

    const month = String(txn.date).slice(0, 7)
    if (!monthTotals.has(txn.category)) {
      monthTotals.set(txn.category, new Map())
      categoryOrder.push(txn.category)
    }
    const byMonth = monthTotals.get(txn.category)
    byMonth.set(month, (byMonth.get(month) || 0) + txn.amount)
  }

  const labels = [...new Set(
    [...monthTotals.values()].flatMap(byMonth => [...byMonth.keys()])
  )].sort()

  const datasets = categoryOrder.map(category => {
    const byMonth = monthTotals.get(category)
    const color = categoryColorMap[category] || '#6b7280'
    return {
      label: category,
      data: labels.map(month => Math.round((byMonth.get(month) || 0) * 100) / 100),
      borderColor: color,
      backgroundColor: color,
      fill: false
    }
  })

  return { labels, datasets }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: 'bottom'
    },
    tooltip: {
      callbacks: {
        label: (context) => `${context.dataset.label}: $${context.parsed.y.toFixed(2)}`
      }
    }
  },
  scales: {
    y: {
      beginAtZero: true
    }
  }
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-4">Spending by Category over Time</h2>
    <div class="h-80">
      <Line
        v-if="chartSeries.datasets.length > 0"
        :data="chartSeries"
        :options="chartOptions"
      />
      <div v-else class="h-full flex items-center justify-center text-gray-400">
        No data available
      </div>
    </div>
  </div>
</template>
