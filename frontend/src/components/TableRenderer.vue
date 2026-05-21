<script setup>
import { computed, ref } from "vue";
import { ChevronDown, ChevronLeft, ChevronRight, ChevronsUpDown, ChevronUp } from "lucide-vue-next";

const props = defineProps({
  tableData: {
    type: Object,
    required: true,
  },
});

const sortKey = ref(props.tableData.columns?.[0] || "");
const sortDir = ref("asc");
const page = ref(1);
const pageSize = 10;

const sortedRows = computed(() => {
  const rows = [...(props.tableData.rows || [])];
  if (!sortKey.value) return rows;

  return rows.sort((a, b) => {
    const left = a[sortKey.value];
    const right = b[sortKey.value];
    if (left === right) return 0;
    const result = left > right ? 1 : -1;
    return sortDir.value === "asc" ? result : -result;
  });
});

const totalPages = computed(() => Math.max(1, Math.ceil(sortedRows.value.length / pageSize)));
const pagedRows = computed(() => sortedRows.value.slice((page.value - 1) * pageSize, page.value * pageSize));

function setSort(column) {
  if (sortKey.value === column) {
    sortDir.value = sortDir.value === "asc" ? "desc" : "asc";
  } else {
    sortKey.value = column;
    sortDir.value = "asc";
  }
  page.value = 1;
}

function nextPage() {
  page.value = Math.min(totalPages.value, page.value + 1);
}

function prevPage() {
  page.value = Math.max(1, page.value - 1);
}
</script>

<template>
  <div class="result-table">
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th v-for="column in tableData.columns" :key="column">
              <button type="button" @click="setSort(column)">
                <span>{{ column }}</span>
                <ChevronUp v-if="sortKey === column && sortDir === 'asc'" :size="14" />
                <ChevronDown v-else-if="sortKey === column" :size="14" />
                <ChevronsUpDown v-else :size="14" />
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, index) in pagedRows" :key="index">
            <td v-for="column in tableData.columns" :key="column">{{ row[column] ?? "—" }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="table-pager">
      <button type="button" :disabled="page === 1" aria-label="Назад" @click="prevPage">
        <ChevronLeft :size="16" />
      </button>
      <span>{{ page }} / {{ totalPages }}</span>
      <button type="button" :disabled="page === totalPages" aria-label="Вперёд" @click="nextPage">
        <ChevronRight :size="16" />
      </button>
    </div>
  </div>
</template>
