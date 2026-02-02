<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  transactions: {
    type: Array,
    default: () => []
  }
})

const sortKey = ref('date')
const sortOrder = ref('desc')
const filterCategory = ref('')
const searchQuery = ref('')

const categoryColors = {
  'Groceries': 'bg-green-100 text-green-800',
  'Dining': 'bg-orange-100 text-orange-800',
  'Transportation': 'bg-blue-100 text-blue-800',
  'Entertainment': 'bg-purple-100 text-purple-800',
  'Utilities': 'bg-yellow-100 text-yellow-800',
  'Shopping': 'bg-pink-100 text-pink-800',
  'Healthcare': 'bg-red-100 text-red-800',
  'Subscriptions': 'bg-indigo-100 text-indigo-800',
  'Income': 'bg-emerald-100 text-emerald-800',
  'Other': 'bg-gray-100 text-gray-800'
}

const categories = computed(() => {
  const cats = [...new Set(props.transactions.map(t => t.category))]
  return cats.sort()
})

const filteredTransactions = computed(() => {
  let result = [...props.transactions]

  if (filterCategory.value) {
    result = result.filter(t => t.category === filterCategory.value)
  }

  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(t =>
      t.description.toLowerCase().includes(query)
    )
  }

  result.sort((a, b) => {
    let aVal = a[sortKey.value]
    let bVal = b[sortKey.value]

    if (sortKey.value === 'date') {
      aVal = new Date(aVal)
      bVal = new Date(bVal)
    }

    if (aVal < bVal) return sortOrder.value === 'asc' ? -1 : 1
    if (aVal > bVal) return sortOrder.value === 'asc' ? 1 : -1
    return 0
  })

  return result
})

const toggleSort = (key) => {
  if (sortKey.value === key) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortOrder.value = 'desc'
  }
}

const formatDate = (date) => {
  return new Date(date).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const formatAmount = (amount) => {
  const prefix = amount < 0 ? '+' : '-'
  return `${prefix}$${Math.abs(amount).toFixed(2)}`
}
</script>

<template>
  <div class="bg-white rounded-xl shadow-sm overflow-hidden">
    <div class="p-6 border-b">
      <h2 class="text-xl font-semibold text-gray-900">Transactions</h2>
      <div class="mt-4 flex flex-col sm:flex-row gap-4">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search transactions..."
          class="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        />
        <select
          v-model="filterCategory"
          class="px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        >
          <option value="">All Categories</option>
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
      </div>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full">
        <thead class="bg-gray-50">
          <tr>
            <th
              class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              @click="toggleSort('date')"
            >
              Date
              <span v-if="sortKey === 'date'">{{ sortOrder === 'asc' ? '↑' : '↓' }}</span>
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Description
            </th>
            <th
              class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
              @click="toggleSort('amount')"
            >
              Amount
              <span v-if="sortKey === 'amount'">{{ sortOrder === 'asc' ? '↑' : '↓' }}</span>
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Category
            </th>
            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              Status
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-200">
          <tr
            v-for="txn in filteredTransactions"
            :key="txn.id"
            :class="{ 'bg-red-50': txn.is_anomaly }"
          >
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
              {{ formatDate(txn.date) }}
            </td>
            <td class="px-6 py-4 text-sm text-gray-900">
              {{ txn.description }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm font-medium" :class="txn.amount < 0 ? 'text-green-600' : 'text-gray-900'">
              {{ formatAmount(txn.amount) }}
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span
                class="px-2 py-1 text-xs font-medium rounded-full"
                :class="categoryColors[txn.category] || 'bg-gray-100 text-gray-800'"
              >
                {{ txn.category }}
              </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap">
              <span v-if="txn.is_anomaly" class="px-2 py-1 text-xs font-medium rounded-full bg-red-100 text-red-800">
                Anomaly
              </span>
              <span v-else class="text-gray-400 text-sm">Normal</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="px-6 py-4 bg-gray-50 border-t">
      <p class="text-sm text-gray-500">
        Showing {{ filteredTransactions.length }} of {{ transactions.length }} transactions
      </p>
    </div>
  </div>
</template>
