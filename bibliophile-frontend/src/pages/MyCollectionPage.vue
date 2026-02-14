<template>
    <q-page padding>
      <div class="row justify-center">
        <div class="col-12 col-md-11 col-lg-9 col-xl-7">
          <!-- Заголовок и кнопка добавления -->
          <div class="row items-center q-mb-md">
            <div class="col">
              <h4 class="q-my-none">Моя коллекция</h4>
            </div>
            <div class="col-auto">
              <q-btn 
                color="teal" 
                label="Добавить книгу" 
                icon="add"
                @click="openAddDialog"
              />
            </div>
          </div>
  
          <!-- Таблица коллекции -->
          <q-table
            :rows="collection"
            :columns="columns"
            row-key="id"
            flat
            class="glass-table"
            v-model:pagination="pagination"
            :rows-per-page-options="[10, 20, 50]"
            @request="onRequest"
          >
            <template v-slot:body-cell-index="props">
              <q-td :props="props" class="text-center">
                {{ props.rowIndex + 1 }}
              </q-td>
            </template>
  
            <template v-slot:body-cell-book_title="props">
              <q-td :props="props">
                <div class="text-weight-bold">{{ props.row.book.title }}</div>
                <div class="text-caption text-grey-6">{{ props.row.book.author }}</div>
              </q-td>
            </template>
  
            <template v-slot:body-cell-acquired_date="props">
              <q-td :props="props">
                {{ new Date(props.row.acquired_date).toLocaleDateString('ru-RU') }}
              </q-td>
            </template>
  
            <template v-slot:body-cell-condition="props">
              <q-td :props="props">
                <q-badge :color="getConditionColor(props.row.condition)">
                  {{ getConditionLabel(props.row.condition) }}
                </q-badge>
              </q-td>
            </template>
  
            <template v-slot:body-cell-actions="props">
              <q-td :props="props" class="text-center">
                <q-btn flat round icon="edit" size="sm" @click="openEditDialog(props.row)" />
                <q-btn flat round icon="delete" size="sm" color="negative" @click="confirmDelete(props.row)" />
              </q-td>
            </template>
          </q-table>
  
          <div class="q-mt-sm text-caption text-grey-7 text-right">
            Всего книг в коллекции: {{ pagination.rowsNumber }}
          </div>
        </div>
      </div>

      <!-- Диалог добавления/редактирования -->
      <q-dialog v-model="dialog.show" persistent>
        <q-card style="min-width: 500px" class="glass-card">
          <q-card-section>
            <div class="text-h6">{{ dialog.isEdit ? 'Редактировать' : 'Добавить' }} книгу в коллекцию</div>
          </q-card-section>

          <q-card-section>
            <q-form @submit.prevent="saveItem" class="q-gutter-md">
              <!-- Выбор автора -->
              <q-select
                v-if="!dialog.isEdit"
                v-model="dialog.form.author"
                :options="availableAuthors"
                label="Автор *"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                input-style="color: white"
                :rules="[val => !!val || 'Выберите автора']"
                clearable
                @update:model-value="onAuthorChange"
              />
              
              <!-- Выбор книги -->
              <q-select
                v-if="!dialog.isEdit"
                v-model="dialog.form.book"
                :options="filteredBooks"
                label="Книга *"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                input-style="color: white"
                :rules="[val => !!val || 'Выберите книгу']"
                :disable="!dialog.form.author"
                :loading="booksLoading"
              />

              <!-- Название книги при редактировании -->
              <q-input
                v-if="dialog.isEdit"
                v-model="dialog.form.book_title"
                label="Книга"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                readonly
                disable
              />

              <!-- Дата приобретения -->
              <q-input
                v-model="dialog.form.acquired_date"
                label="Дата приобретения *"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                mask="##.##.####"
                fill-mask
                :rules="[val => !!val || 'Введите дату']"
              >
                <template v-slot:append>
                  <q-icon name="event" class="cursor-pointer">
                    <q-popup-proxy cover transition-show="scale" transition-hide="scale">
                      <q-date v-model="dialog.form.acquired_date" mask="DD.MM.YYYY" />
                    </q-popup-proxy>
                  </q-icon>
                </template>
              </q-input>

              <!-- Состояние -->
              <q-select
                v-model="dialog.form.condition"
                :options="conditionOptions"
                label="Состояние *"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                :rules="[val => !!val || 'Выберите состояние']"
                emit-value
                map-options
              />

              <!-- Заметки -->
              <q-input
                v-model="dialog.form.notes"
                label="Заметки"
                outlined
                color="teal"
                bg-color="rgba(0,0,0,0.2)"
                type="textarea"
                rows="3"
              />

              <div class="row justify-end q-gutter-sm">
                <q-btn flat label="Отмена" v-close-popup />
                <q-btn 
                  type="submit" 
                  color="teal" 
                  :label="dialog.isEdit ? 'Сохранить' : 'Добавить'"
                  :loading="dialog.loading"
                />
              </div>
            </q-form>
          </q-card-section>
        </q-card>
      </q-dialog>
    </q-page>
</template>

<script setup>
import { ref, onMounted} from 'vue'
import { useAuthStore } from 'src/stores/auth'
import { useQuasar, Dialog } from 'quasar'

const $q = useQuasar()
const authStore = useAuthStore()

// ==================== СОСТОЯНИЯ ====================
const collection = ref([])
const availableAuthors = ref([])
const filteredBooks = ref([])
const booksLoading = ref(false)

// Таблица
const pagination = ref({
  page: 1,
  rowsPerPage: 10,
  rowsNumber: 0,
  sortBy: 'acquired_date',
  descending: true
})

// Диалог
const dialog = ref({
  show: false,
  isEdit: false,
  loading: false,
  form: {
    id: null,
    author: null,
    book: null,
    book_title: '',
    acquired_date: '',
    condition: 'good',
    notes: ''
  }
})

// ==================== КОНСТАНТЫ ====================
const columns = [
  { name: 'index', label: '№', field: '', align: 'center', sortable: false },
  { name: 'book_title', label: 'Книга', field: 'book', align: 'left', sortable: true },
  { name: 'acquired_date', label: 'Дата приобретения', field: 'acquired_date', align: 'center', sortable: true },
  { name: 'condition', label: 'Состояние', field: 'condition', align: 'center', sortable: true },
  { name: 'notes', label: 'Заметки', field: 'notes', align: 'left', sortable: false },
  { name: 'actions', label: 'Действия', field: '', align: 'center', sortable: false }
]

const conditionOptions = [
  { label: 'Новая', value: 'new' },
  { label: 'Хорошее', value: 'good' },
  { label: 'Удовлетворительное', value: 'satisfactory' },
  { label: 'Плохое', value: 'poor' }
]

// ==================== ЗАГРУЗКА ДАННЫХ ====================
async function loadCollection() {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/collections/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  if (sortBy) {
    const ordering = descending ? `-${sortBy}` : sortBy
    url += `&ordering=${ordering}`
  }
  
  try {
    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${authStore.token}`
      }
    })
    
    if (!response.ok) {
      throw new Error('Failed to load collection')
    }
    
    const data = await response.json()
    collection.value = data.results
    pagination.value.rowsNumber = data.count
  } catch (err) {
    console.error('Failed to load collection:', err)
    $q.notify({
      type: 'negative',
      message: 'Ошибка при загрузке коллекции'
    })
  }
}

async function loadAvailableAuthors() {
  try {
    const response = await fetch('/api/authors/?limit=200')
    const data = await response.json()
    availableAuthors.value = data.results.map(author => ({
      label: `${author.last_name} ${author.first_name?.[0]}. ${author.patronymic?.[0] || ''}.`,
      value: author.id
    }))
  } catch (err) {
    console.error('Failed to load authors:', err)
  }
}

async function loadBooksByAuthor(authorId) {
  if (!authorId) {
    filteredBooks.value = []
    return
  }
  
  booksLoading.value = true
  try {
    const response = await fetch(`/api/books/?author=${authorId}&limit=200`)
    const data = await response.json()
    
    filteredBooks.value = data.results.map(book => ({
      label: `${book.title} (${book.publish_year})`,
      value: book.id
    }))
  } catch (err) {
    console.error('Failed to load books by author:', err)
    filteredBooks.value = []
  } finally {
    booksLoading.value = false
  }
}

// ==================== ОБРАБОТЧИКИ ====================
function onAuthorChange() {
  dialog.value.form.book = null
  const author = dialog.value.form.author
  if (author) {
    loadBooksByAuthor(author.value)
  }
}

const onRequest = async ({ pagination: newPagination }) => {
  pagination.value = { ...pagination.value, ...newPagination }
  await loadCollection()
}

// ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================
function getConditionLabel(condition) {
  const map = {
    'new': 'Новая',
    'good': 'Хорошее',
    'satisfactory': 'Удовлетворительное',
    'poor': 'Плохое'
  }
  return map[condition] || condition
}

function getConditionColor(condition) {
  const map = {
    'new': 'green',
    'good': 'teal',
    'satisfactory': 'orange',
    'poor': 'red'
  }
  return map[condition] || 'grey'
}

// ==================== CRUD ОПЕРАЦИИ ====================
function openAddDialog() {
  dialog.value = {
    show: true,
    isEdit: false,
    loading: false,
    form: {
      id: null,
      author: null,
      book: null,
      book_title: '',
      acquired_date: new Date().toLocaleDateString('ru-RU'),
      condition: 'good',
      notes: ''
    }
  }
  loadAvailableAuthors()
}

function openEditDialog(item) {
  dialog.value = {
    show: true,
    isEdit: true,
    loading: false,
    form: {
      id: item.id,
      author: null,
      book: null,
      book_title: item.book.title,
      acquired_date: new Date(item.acquired_date).toLocaleDateString('ru-RU'),
      condition: item.condition,
      notes: item.notes || ''
    }
  }
}

async function saveItem() {
  dialog.value.loading = true
  
  try {
    if (dialog.value.isEdit) {
      await updateItem()
    } else {
      await addItem()
    }
  } catch (err) {
    console.error('Failed to save:', err)
    $q.notify({
      type: 'negative',
      message: 'Ошибка при сохранении'
    })
  } finally {
    dialog.value.loading = false
  }
}

async function addItem() {
  // Валидация
  if (!dialog.value.form.book) {
    $q.notify({
      type: 'warning',
      message: 'Выберите книгу'
    })
    dialog.value.loading = false
    return
  }

  const formData = {
    book_id: dialog.value.form.book.value,
    acquired_date: dialog.value.form.acquired_date.split('.').reverse().join('-'),
    condition: dialog.value.form.condition,
    notes: dialog.value.form.notes || ''
  }
  
  try {
    const response = await fetch('/api/collections/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.token}`
      },
      body: JSON.stringify(formData)
    })
    
    if (response.ok) {
      dialog.value.show = false
      await loadCollection()
      $q.notify({
        type: 'positive',
        message: 'Книга добавлена в коллекцию'
      })
    } else {
      const error = await response.json()
      console.error('Server error:', error)
      $q.notify({
        type: 'negative',
        message: error.book_id?.[0] || error.message || 'Ошибка при добавлении'
      })
    }
  } catch (err) {
    console.error('Failed to add:', err)
    $q.notify({
      type: 'negative',
      message: 'Ошибка при добавлении'
    })
  }
}

async function updateItem() {
  const formData = {
    acquired_date: dialog.value.form.acquired_date.split('.').reverse().join('-'),
    condition: dialog.value.form.condition,
    notes: dialog.value.form.notes || ''
  }
  
  const response = await fetch(`/api/collections/${dialog.value.form.id}/`, {
    method: 'PATCH',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${authStore.token}`
    },
    body: JSON.stringify(formData)
  })
  
  if (response.ok) {
    dialog.value.show = false
    await loadCollection()
    $q.notify({
      type: 'positive',
      message: 'Запись обновлена'
    })
  } else {
    const error = await response.json()
    console.error('Server error:', error)
    $q.notify({
      type: 'negative',
      message: 'Ошибка при обновлении'
    })
    throw new Error('Failed to update')
  }
}

function confirmDelete(item) {
  Dialog.create({
    title: 'Удаление',
    message: `Убрать "${item.book?.title || item.book}" из коллекции?`,
    ok: {
      label: 'Удалить',
      color: 'negative'
    },
    cancel: {
      label: 'Отмена',
      color: 'grey'
    },
    persistent: true
  }).onOk(async () => {
    await deleteItem(item.id)
  })
}

async function deleteItem(id) {
  try {
    const response = await fetch(`/api/collections/${id}/`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${authStore.token}`
      }
    })
    
    if (response.ok) {
      await loadCollection()
      $q.notify({
        type: 'info',
        message: 'Книга удалена из коллекции'
      })
    }
  } catch (err) {
    console.error('Failed to delete:', err)
    $q.notify({
      type: 'negative',
      message: 'Ошибка при удалении'
    })
  }
}

// ==================== ИНИЦИАЛИЗАЦИЯ ====================
onMounted(() => {
  loadCollection()
})
</script>