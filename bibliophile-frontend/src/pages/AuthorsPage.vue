<template>
    <q-page padding>
      <div class="row justify-center">
        <div class="col-12 col-md-10 col-lg-8 col-xl-6">
          <!-- Заголовок и поиск (существующий код) -->
          <div class="row items-center q-mb-md">
            <div class="col">
              <h4 class="q-my-none">Авторы</h4>
            </div>
            <div class="col-auto">
              <q-input 
                v-model="searchQuery"
                label="Поиск автора..."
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
            <!-- КНОПКА ДОБАВЛЕНИЯ -->
            <div class="col-auto q-ml-md">
              <q-btn 
                color="teal" 
                label="Добавить автора" 
                icon="add"
                @click="openAddDialog"
              />
            </div>
          </div>
  
          <!-- Таблица авторов -->
          <q-table
            :rows="authors"
            :columns="columns"
            row-key="id"
            flat
            class="glass-table"
            v-model:pagination="pagination"
            :rows-per-page-options="[10, 20, 50]"
            @request="onRequest"
          >
          <template v-slot:body="props">
            <q-tr :style="props.rowIndex % 2 === 0 ? evenRowStyle : oddRowStyle">
              <!-- № -->
              <q-td key="index" class="text-center">
                {{ props.rowIndex + 1 }}
              </q-td>
              
              <!-- ФИО - клик открывает информацию об авторе -->
              <q-td key="full_name" class="text-left">
                <a 
                  href="#" 
                  class="text-weight-bold text-white" 
                  style="text-decoration: none;"
                  @click.prevent="openAuthorInfo(props.row)"
                >
                  {{ props.row.last_name }} {{ props.row.first_name }} {{ props.row.patronymic }}
                </a>
              </q-td>
              
              <!-- Год рождения -->
              <q-td key="birth_year" class="text-center">
                {{ props.row.birth_year || '—' }}
              </q-td>
              
              <!-- Количество книг - клик открывает книги автора -->
              <q-td key="books_count" class="text-center">
                <q-badge 
                  color="teal" 
                  class="cursor-pointer"
                  @click="goToAuthorBooks(props.row)"
                >
                  {{ props.row.books_count || 0 }}
                </q-badge>
              </q-td>
            </q-tr>
          </template>
          </q-table>
          <div class="q-mt-sm text-caption text-white-7 text-right">
            По Вашему запросу найдено {{ pagination.rowsNumber }} авторов
          </div>
        </div>
      </div>
      <!-- Компонент ошибки -->
      <ErrorNotification 
        v-model="showError" 
        :message="errorMessage"
      />
    </q-page>

    <!-- Диалог с информацией об авторе -->
    <q-dialog v-model="infoDialog.show" persistent>
      <q-card class="glass-card" style="min-width: 500px; max-width: 700px;">
        <q-card-section class="row items-center">
          <div class="text-h5">
            {{ infoDialog.author?.last_name }} {{ infoDialog.author?.first_name }} {{ infoDialog.author?.patronymic }}
          </div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>

        <q-card-section class="q-gutter-md">
          <!-- Год рождения -->
          <div v-if="infoDialog.author?.birth_year">
            <div class="text-caption text-grey-6">Год рождения</div>
            <div>{{ infoDialog.author.birth_year }}</div>
          </div>

          <!-- Биография -->
          <div v-if="infoDialog.author?.biography">
            <div class="text-caption text-grey-6">Биография</div>
            <div class="text-body2" style="max-height: 300px; overflow-y: auto; background: rgba(0,0,0,0.2); padding: 12px; border-radius: 4px;">
              {{ infoDialog.author.biography }}
            </div>
          </div>

          <!-- Статистика -->
          <div>
            <div class="text-caption text-grey-6">Книг в каталоге</div>
            <div class="text-h6 text-teal">{{ infoDialog.author?.books_count || 0 }}</div>
          </div>
        </q-card-section>

        <q-card-actions align="right" class="q-pa-md">
          <q-btn 
            color="teal" 
            label="Смотреть книги" 
            icon="menu_book"
            @click="goToAuthorBooks(infoDialog.author)"
          />
          <q-btn flat label="Закрыть" color="white" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>

  <!-- Диалог добавления/редактирования автора -->
    <q-dialog v-model="authorDialog.show" persistent>
      <q-card style="min-width: 500px" class="glass-card">
        <q-card-section>
          <div class="text-h6">{{ authorDialog.isEdit ? 'Редактировать' : 'Новый' }} автор</div>
        </q-card-section>

        <q-card-section>
          <q-form @submit.prevent="saveAuthor" class="q-gutter-md">
            <!-- Фамилия -->
            <q-input
              v-model="authorDialog.form.last_name"
              label="Фамилия *"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
              :rules="[val => !!val?.trim() || 'Введите фамилию']"
              autofocus
            />

            <!-- Имя -->
            <q-input
              v-model="authorDialog.form.first_name"
              label="Имя *"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
              :rules="[val => !!val?.trim() || 'Введите имя']"
            />

            <!-- Отчество (необязательное) -->
            <q-input
              v-model="authorDialog.form.patronymic"
              label="Отчество"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
            />

            <!-- Год рождения (необязательный) -->
            <q-input
              v-model="authorDialog.form.birth_year"
              label="Год рождения"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
              type="number"
              :rules="[
                val => !val || (val > 1800 && val < 2026) || 'Год должен быть между 1800 и 2026'
              ]"
            />

            <!-- Биография -->
            <q-input
              v-model="authorDialog.form.biography"
              label="Биография"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
              type="textarea"
              rows="4"
            />

            <div class="row justify-end q-gutter-sm">
              <q-btn flat label="Отмена" v-close-popup />
              <q-btn 
                type="submit" 
                color="teal" 
                :label="authorDialog.isEdit ? 'Сохранить' : 'Создать'"
                :loading="authorDialog.loading"
              />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </q-dialog>  
  </template>


<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useAuthStore } from 'src/stores/auth'
import ErrorNotification from 'components/ErrorNotification.vue'

const $q = useQuasar()
const router = useRouter()
const authStore = useAuthStore()

const authors = ref([])
const searchQuery = ref('')

// Добавляем состояния
const showError = ref(false)
const errorMessage = ref('')

const pagination = ref({
  page: 1,
  rowsPerPage: 10,
  rowsNumber: 0,
  sortBy: 'last_name',
  descending: false
})

const evenRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.4)',
}
const oddRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.1)'
}

const columns = [
  { name: 'index', label: '№', field: '', align: 'center', sortable: false },
  { name: 'full_name', label: 'ФИО', field: 'full_name', align: 'left', sortable: true },
  { name: 'birth_year', label: 'Год рождения', field: 'birth_year', align: 'center', sortable: true },
  { name: 'books_count', label: 'Книг', field: 'books_count', align: 'center', sortable: true }
]

async function loadAuthors() {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/authors/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  if (searchQuery.value) {
    url += `&search=${encodeURIComponent(searchQuery.value)}`
  }
  
  if (sortBy) {
    const fieldMap = {
      'full_name': 'last_name',
      'birth_year': 'birth_year',
      'books_count': 'books_count'
    }
    const field = fieldMap[sortBy] || sortBy
    const ordering = descending ? `-${field}` : field
    url += `&ordering=${ordering}`
  }
  
  try {
    const response = await fetch(url)
    const data = await response.json()
    authors.value = data.results
    pagination.value.rowsNumber = data.count
  } catch (err) {
    console.error('Ошибка загрузки авторов:', err)
    errorMessage.value = 'Ошибка Загрузки авторов'
    showError.value = true
  }
}

function onSearch() {
  pagination.value.page = 1
  loadAuthors()
}

function onRequest({ pagination: newPagination }) {
  pagination.value = { ...pagination.value, ...newPagination }
  loadAuthors()
}

function goToAuthorBooks(author) {
  router.push(`/books?author=${author.id}`)
}


// Состояние диалога
const authorDialog = ref({
  show: false,
  isEdit: false,
  loading: false,
  form: {
    id: null,
    last_name: '',
    first_name: '',
    patronymic: '',
    birth_year: null,
    biography: ''
  }
})

// Открыть диалог добавления
function openAddDialog() {
  authorDialog.value = {
    show: true,
    isEdit: false,
    loading: false,
    form: {
      id: null,
      last_name: '',
      first_name: '',
      patronymic: '',
      birth_year: null,
      biography: ''
    }
  }
}


// Сохранить автора
async function saveAuthor() {
  authorDialog.value.loading = true
  
  // Подготавливаем данные
  const formData = {
    last_name: authorDialog.value.form.last_name.trim(),
    first_name: authorDialog.value.form.first_name.trim(),
    patronymic: authorDialog.value.form.patronymic?.trim() || '',
    birth_year: authorDialog.value.form.birth_year,
    biography: authorDialog.value.form.biography?.trim() || ''
  }
  
  // Убираем пустой год
  if (!formData.birth_year) delete formData.birth_year
  
  try {
    const url = authorDialog.value.isEdit 
      ? `/api/authors/${authorDialog.value.form.id}/`
      : '/api/authors/'
    
    const method = authorDialog.value.isEdit ? 'PATCH' : 'POST'
    
    const response = await fetch(url, {
      method: method,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.token}`
      },
      body: JSON.stringify(formData)
    })
    
    if (response.ok) {
      authorDialog.value.show = false
      await loadAuthors() // Перезагружаем список
      $q.notify({
        type: 'positive',
        message: authorDialog.value.isEdit ? 'Автор обновлён' : 'Автор добавлен'
      })
    } else {
      const error = await response.json()
      console.error('Server error:', error)
      errorMessage.value = 'Ошибка при сохранении'
      showError.value = true
    }
  } catch (err) {
    console.error('Failed to save:', err)
    errorMessage.value = 'Ошибка при сохранении'
    showError.value = true
  } finally {
    authorDialog.value.loading = false
  }
}

// Информация об авторе
const infoDialog = ref({
  show: false,
  author: null
})

function openAuthorInfo(author) {
  infoDialog.value = {
    show: true,
    author: author
  }
}

// Интервал обновления (будем брать из localStorage)
const refreshInterval = ref(30)
let refreshTimer = null

// Функция для старта автообновления
function startAutoRefresh() {
  if (refreshTimer) clearInterval(refreshTimer)
  if (refreshInterval.value === 0) return
  
  refreshTimer = setInterval(() => {
    loadAuthors()
    $q.notify({
      type: 'info',
      message: 'Данные обновлены',
      timeout: 1000
    })
  }, refreshInterval.value * 1000)
}

function stopAutoRefresh() {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

// Следим за изменением интервала
watch(refreshInterval, () => {
  stopAutoRefresh()
  startAutoRefresh()
})

// При монтировании читаем сохраненное значение
const savedInterval = localStorage.getItem('refreshInterval')
if (savedInterval) {
  refreshInterval.value = parseInt(savedInterval)
}


// В onMounted добавляем старт автообновления
onMounted(() => {
  loadAuthors()
  startAutoRefresh()
})

// При размонтировании чистим таймер
onUnmounted(() => {
  stopAutoRefresh()
})
</script>