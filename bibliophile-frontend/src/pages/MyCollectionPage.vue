<template>
    <q-page padding>
      <div class="row justify-center">
        <div class="col-13 col-md-12 col-lg-10 col-xl-8">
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
            <!-- ЕДИНСТВЕННЫЙ СЛОТ ДЛЯ ВСЕХ СТРОК -->
            <template v-slot:body="props">
              <q-tr :style="props.rowIndex % 2 === 0 ? evenRowStyle : oddRowStyle">
                <!-- № -->
                <q-td key="index" :props="props" class="text-center">
                  {{ props.rowIndex + 1 }}
                </q-td>
                
                <!-- Обложка -->
                <q-td key="cover" :props="props" class="text-center">
                  <q-avatar 
                    size="40px" 
                    rounded
                    class="cursor-pointer"
                    @click="openCoverPopup(props.row.book.cover_url, props.row.book.title)"
                  >
                    <img 
                      :src="props.row.book.cover_url || 'https://cdn.quasar.dev/img/book-default.png'" 
                      @error="(e) => e.target.src = 'https://cdn.quasar.dev/img/book-default.png'"
                    >
                  </q-avatar>
                </q-td>
                
                <!-- Название книги -->
                <q-td key="book_title" :props="props" class="text-left">
                  <div>
                    <a 
                      href="#" 
                      class="text-weight-bold text-white" 
                      style="text-decoration: none;"
                      @click.prevent="openInfoDialog(props.row.book)"
                    >
                      {{ props.row.book.title }}
                    </a>
                  </div>
                </q-td>
                <!-- Автор -->
                <q-td key="author" :props="props" class="text-left">
                  {{ props.row.book.author }}
                </q-td>
                <!-- Дата приобретения -->
                <q-td key="acquired_date" :props="props" class="text-center">
                  {{ new Date(props.row.acquired_date).toLocaleDateString('ru-RU') }}
                </q-td>
                
                <!-- Состояние -->
                <q-td key="condition" :props="props" class="text-center">
                  <q-badge :color="getConditionColor(props.row.condition)">
                    {{ getConditionLabel(props.row.condition) }}
                  </q-badge>
                </q-td>
                
                <!-- Заметки -->
                <q-td key="notes" :props="props" class="text-left">
                  {{ props.row.notes }}
                </q-td>
                
                <!-- Действия -->
                <q-td key="actions" :props="props" class="text-center">
                  <q-btn flat round icon="edit" size="sm" @click="openEditDialog(props.row)" />
                  <q-btn flat round icon="delete" size="sm" color="negative" @click="confirmDelete(props.row)" />
                </q-td>
              </q-tr>
            </template>
          </q-table>  
          <div class="q-mt-sm text-caption text-white-7 text-right">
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
        <!-- Попап с обложкой -->
        <q-dialog 
          v-model="coverDialog.show" 
          transition-show="scale" 
          transition-hide="scale"
          backdrop-filter="blur(2px)"
        >
          <q-card style="background: transparent; box-shadow: none; width: auto; max-width: 90vw;">
            <img 
              :src="coverDialog.url" 
              :alt="coverDialog.title"
              style="max-height: 80vh; max-width: 100%; object-fit: contain; border-radius: 12px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);"
              @click="coverDialog.show = false"
            >
          </q-card>
        </q-dialog>
          <!-- Диалог с информацией о книге -->
          <q-dialog v-model="infoDialog.show" persistent>
            <q-card class="glass-card" style="min-width: 600px; max-width: 800px; width: 90%;">
              <q-card-section class="row items-center">
                <div class="text-h5">{{ infoDialog.book?.title }}</div>
                <q-space />
                <q-btn icon="close" flat round dense v-close-popup />
              </q-card-section>

              <q-card-section class="row q-col-gutter-lg">
                <!-- Обложка -->
                <div class="col-5">
                  <img 
                    :src="infoDialog.book?.cover_url || 'https://cdn.quasar.dev/img/book-default.png'"
                    :alt="infoDialog.book?.title"
                    style="width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.2);"
                    @error="(e) => e.target.src = 'https://cdn.quasar.dev/img/book-default.png'"
                  >
                </div>

                <!-- Информация -->
                <div class="col-7">
                  <div class="q-mb-md">
                    <span class="text-caption text-grey-6">Автор:</span>
                    <div class="text-h6">{{ infoDialog.book?.author }}</div>
                  </div>

                  <div class="q-mb-md">
                    <span class="text-caption text-grey-6">Год издания:</span>
                    <div class="text-subtitle1">{{ infoDialog.book?.publish_year || '—' }}</div>
                  </div>

                  <div class="q-mb-md" v-if="infoDialog.book?.publisher">
                    <span class="text-caption text-grey-6">Издательство:</span>
                    <div class="text-subtitle1">{{ infoDialog.book.publisher }}</div>
                  </div>

                  <div class="q-mb-md" v-if="infoDialog.book?.isbn">
                    <span class="text-caption text-grey-6">ISBN:</span>
                    <div class="text-subtitle2">{{ infoDialog.book.isbn }}</div>
                  </div>

                  <div class="q-mb-md" v-if="infoDialog.book?.description">
                    <span class="text-caption text-grey-6">Описание:</span>
                    <div class="text-body2" style="max-height: 200px; overflow-y: auto; background: rgba(0,0,0,0.2); padding: 8px; border-radius: 4px;">
                      {{ infoDialog.book.description }}
                    </div>
                  </div>
                </div>
              </q-card-section>

              <q-card-actions align="right" class="q-pa-md">
                <q-btn flat label="Закрыть" color="white" v-close-popup />
              </q-card-actions>
            </q-card>
          </q-dialog>
          <!-- Компонент ошибки -->
          <ErrorNotification 
            v-model="showError" 
            :message="errorMessage"
          />
    </q-page>
</template>

<script setup>
import { ref, onMounted} from 'vue'
import { useAuthStore } from 'src/stores/auth'
import { useQuasar, Dialog } from 'quasar'
import ErrorNotification from 'components/ErrorNotification.vue'

const $q = useQuasar()
const authStore = useAuthStore()

// Добавляем состояния для ошибок
const showError = ref(false)
const errorMessage = ref('')

// ==================== СОСТОЯНИЯ ====================
const collection = ref([])
const availableAuthors = ref([])
const filteredBooks = ref([])
const booksLoading = ref(false)

// Чередование цветов в строках таблицы
const evenRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.4)',
}
const oddRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.1)'
}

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
  { name: 'cover', label: 'Обложка', field: 'cover', align: 'center', sortable: false },
  { name: 'book_title', label: 'Книга', field: 'book', align: 'left', sortable: true },
  { name: 'author', label: 'Автор', field: 'book.author', align: 'left', sortable: true },
  { name: 'acquired_date', label: 'Дата приобретения', field: 'acquired_date', align: 'center', sortable: true },
  { name: 'condition', label: 'Состояние', field: 'condition', align: 'center', sortable: true },
  { name: 'notes', label: 'Заметки', field: 'notes', align: 'left', sortable: false },
  { name: 'actions', label: 'Действия', field: '', align: 'center', sortable: false }
]

const conditionOptions = [
  { label: 'Новая', value: 1 },
  { label: 'Хорошее', value: 2 },
  { label: 'Удовлетворительное', value: 3 },
  { label: 'Плохое', value: 4 }
]

// ==================== ЗАГРУЗКА ДАННЫХ ====================
async function loadCollection() {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/collections/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  if (sortBy) {
    const fieldMap = {
      'author': 'book__author__last_name',
      'book_title': 'book__title',
      'acquired_date': 'acquired_date',
      'condition': 'condition'
    }
    const field = fieldMap[sortBy] || sortBy
    const ordering = descending ? `-${field}` : field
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
    console.error('Ошибка загрузки коллекции:', err)
    errorMessage.value = 'Ошибка загрузки издательств'
    showError.value = true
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
    console.error('Ошибка при загрузке автора:', err)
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
    console.error('Ошибка при загрузке автора:', err)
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
    1: 'Новая',
    2: 'Хорошее',
    3: 'Удовлетворительное',
    4: 'Плохое'
  }
  return map[condition] || condition
}

function getConditionColor(condition) {
  const map = {
    1: 'green',
    2: 'teal',
    3: 'orange',
    4: 'red'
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
      condition: 2,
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
    console.error('Ошибка при сохранении:', err)
    errorMessage.value = 'Ошибка при сохранении'
    showError.value = true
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
    console.error('Ошибка при добавлении:', err)
    errorMessage.value = 'Ошибка загрузки издательств'
    showError.value = true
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
    errorMessage.value = 'Ошибка при обновлении'
    showError.value = true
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
    errorMessage.value = 'Ошибка при удалении'
    showError.value = true
  }
}

// ==================== ПОПАП ОБЛОЖКИ ====================
const coverDialog = ref({
  show: false,
  url: '',
  title: ''
})

function openCoverPopup(url, title) {
  if (!url) return
  
  coverDialog.value = {
    show: true,
    url: url,
    title: title
  }
}

// ==================== ИНФО ПО КНИГЕ ====================
const infoDialog = ref({
  show: false,
  book: null
})

function openInfoDialog(book) {
  infoDialog.value = {
    show: true,
    book: book
  }
}

// ==================== ИНИЦИАЛИЗАЦИЯ ====================
onMounted(() => {
  loadCollection()
})
</script>