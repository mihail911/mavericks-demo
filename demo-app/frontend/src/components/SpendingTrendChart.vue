<script setup>
import { computed } from 'vue'
import { Line } from 'vue-chartjs'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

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
  'Other': '#6b7280'
}

const monthlyData = computed(() => {
  const grouped = {}
  props.transactions
    .filter(t => t.amount > 0 && t.category !== 'Income')
    .forEach(t => {
      const date = new Date(t.date)
      const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
      if (!grouped[monthKey]) grouped[monthKey] = {}
      if (!grouped[monthKey][t.category]) grouped[monthKey][t.category] = 0
      grouped[monthKey][t.category] += t.amount
    })
  return grouped
})

const sortedMonths = computed(() => {
  return Object.keys(monthlyData.value).sort()
})

const monthLabels = computed(() => {
  return sortedMonths.value.map(key => {
    const [year, month] = key.split('-')
    const date = new Date(parseInt(year), parseInt(month) - 1)
    return date.toLocaleDateString('en-US', { year: 'numeric', month: 'short' })
  })
})

const categories = computed(() => {
  const cats = new Set()
  Object.values(monthlyData.value).forEach(monthData => {
    Object.keys(monthData).forEach(cat => cats.add(cat))
  })
  return Array.from(cats).sort()
})

const chartData = computed(() => {
  const datasets = categories.value.map(category => ({
    label: category,
    data: sortedMonths.value.map(month => monthlyData.value[month]?.[category] || 0),
    borderColor: categoryColorMap[category] || '#6b7280',
    backgroundColor: categoryColorMap[category] || '#6b7280',
    tension: 0.3,
    fill: false,
    pointRadius: 4,
    pointHoverRadius: 6
  }))

  return {
    labels: monthLabels.value,
    datasets
  }
})

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  interaction: {
    mode: 'index',
    intersect: false
  },
  plugins: {
    legend: {
      position: 'bottom',
      labels: {
        padding: 15,
        usePointStyle: true,
        pointStyle: 'circle'
      }
    },
    tooltip: {
      callbacks: {
        label: (context) => {
          const value = context.parsed.y
          return `${context.dataset.label}: $${value.toFixed(2)}`
        }
      }
    }
  },
  scales: {
    x: {
      grid: {
        display: false
      }
    },
    y: {
      beginAtZero: true,
      ticks: {
        callback: (value) => `$${value}`
      }
    }
  }
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm p-6">
    <h2 class="text-xl font-semibold text-gray-900 mb-4">Spending Trends Over Time</h2>
    <div class="h-80">
      <Line v-if="transactions.length > 0" :data="chartData" :options="chartOptions" />
      <div v-else class="h-full flex items-center justify-center text-gray-400">
        No data available
      </div>
    </div>
  </div>
</template>
