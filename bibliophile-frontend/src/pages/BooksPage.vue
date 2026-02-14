<template>
  <q-page padding>
    <!-- <p>Текущие значения: page={{ pagination.page }}, rowsPerPage={{ pagination.rowsPerPage }}</p>-->
    <div class="row justify-center">
      <div class="col-12 col-md-10 col-lg-8 col-xl-6">
        <!-- Заголовок и Поиск книги -->
        <div class="row items-center q-mb-md">
        <div class="col">
          <h4 class="q-my-none">Список книг</h4>
        </div>
        <div class="col-auto">
          <q-input 
            v-model="searchQuery"
            label="Поиск..."
            dense
            outlined
            debounce="500"
            style="width: 300px"
            @update:model-value="onSearch"
            color="teal"
            bg-color="dark"
          >
            <template v-slot:append>
              <q-icon name="search" />
            </template>
          </q-input>
        </div>
      </div>

      <!-- Таблица -->
        <q-table
          :rows="books"
          :columns="columns"
          row-key="id"
          flat
          class="glass-table"
          v-model:pagination="pagination"
          :rows-per-page-options="[10, 20, 50]"
          :body-row-class="(row, index) => index % 2 === 0 ? 'even-row' : 'odd-row'"
          @request="onRequest"
        >
          <!-- СЛОТ ДЛЯ СТРОК -->
          <template v-slot:body="props">
              <q-tr :style="props.rowIndex % 2 === 0 ? evenRowStyle : oddRowStyle">
                <!-- № -->
                <q-td key="index" class="text-center">
                  {{ props.rowIndex + 1 }}
                </q-td>
                <!-- Название -->
                <q-td key="title" class="text-left">
                  {{ props.row.title }}
                </q-td>
                <!-- Автор -->
                <q-td key="author" class="text-left">
                  {{ props.row.author }}
                </q-td>
                <!-- Год -->
                <q-td key="year" class="text-center">
                  {{ props.row.publish_year }}
                </q-td>
              </q-tr>
            </template>
        </q-table>
      </div>
    </div>
  </q-page>
</template>




<script setup>
import { ref, onMounted } from 'vue'

const books = ref([])
const pagination = ref({
  page: 1,
  rowsPerPage: 10,
  rowsNumber: 0,
  sortBy: undefined,
  descending: false
})
const searchQuery = ref('')

// Чередование цветов в строках таблицы
const evenRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.4)',
}
const oddRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.1)'
}

const columns = [
  {
    name: 'index',
    label: '№',
    field: '',
    align: 'center',
    headerStyle: 'text-align: center',
    sortable: false
  },
  {
    name: 'title',
    label: 'Название',
    field: 'title',
    align: 'left',
    sortable: true
  },
  {
    name: 'author',
    label: 'Автор',
    field: 'author',
    align: 'left',
    sortable: true
  },
  {
    name: 'year',
    label: 'Год',
    field: 'publish_year',
    align: 'center',
    sortable: true
  }
]

// Общая функция загрузки книг
const loadBooks = async () => {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/books/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  // Добавляем поиск
  if (searchQuery.value) {
    url += `&search=${encodeURIComponent(searchQuery.value)}`
  }
  
  // Добавляем сортировку
  if (sortBy) {
    const fieldMap = {
      'author': 'author__last_name',
      'year': 'publish_year',
      'title': 'title',
      'id': 'id'
    }
    const field = fieldMap[sortBy] || sortBy
    const ordering = descending ? `-${field}` : field
    url += `&ordering=${ordering}`
  }
  
  const response = await fetch(url)
  const data = await response.json()
  books.value = data.results
  pagination.value.rowsNumber = data.count
}

// Обработчик поиска
const onSearch = () => {
  pagination.value.page = 1  // сбрасываем на первую страницу
  loadBooks()
}

// Обработчик запросов таблицы (пагинация, сортировка)
const onRequest = async ({ pagination: newPagination }) => {
  pagination.value = { ...pagination.value, ...newPagination }
  await loadBooks()
}

onMounted(() => {
  loadBooks()
})
</script>
