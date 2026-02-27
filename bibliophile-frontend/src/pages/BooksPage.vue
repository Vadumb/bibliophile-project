<template>
  <q-page padding>
    <!-- <p>Текущие значения: page={{ pagination.page }}, rowsPerPage={{ pagination.rowsPerPage }}</p>-->
    <div class="row justify-center">
      <div class="col-12 col-md-11 col-lg-9 col-xl-7">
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
        <div class="col-auto q-ml-md">
            <q-btn 
              color="teal" 
              label="Добавить книгу" 
              icon="add"
              @click="openAddDialog"
            />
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
          @request="onRequest"
        >
          <!-- СЛОТ ДЛЯ СТРОК -->
          <template v-slot:body="props">
              <q-tr :style="props.rowIndex % 2 === 0 ? evenRowStyle : oddRowStyle">
                <!-- № -->
                <q-td key="index" class="text-center">
                  {{ props.rowIndex + 1 }}
                </q-td>
                <!-- Обложка -->
                <q-td key="cover" class="text-center">
                  <q-avatar 
                    size="40px" 
                    rounded
                    class="cursor-pointer"
                    @click="openCoverPopup(props.row.cover_url, props.row.title)"
                  >
                    <img 
                      :src="props.row.cover_url || 'https://cdn.quasar.dev/img/book-default.png'" 
                      @error="(e) => e.target.src = 'https://cdn.quasar.dev/img/book-default.png'"
                    >
                  </q-avatar>
                </q-td>
                  <!-- Название книги -->
                  <q-td key="title" class="text-left">
                    <a 
                      href="#" 
                      class="text-weight-bold" 
                      style="text-decoration: none; color: white;"
                      @click.prevent="openInfoDialog(props.row)"
                    >
                      {{ props.row.title }}
                    </a>
                  </q-td>
                <!-- Автор -->
                <q-td key="author" class="text-left">
                  {{ props.row.author }}
                </q-td>
                <!-- Издательство -->
                <q-td key="publisher" class="text-left">
                  {{ props.row.publisher }}
                </q-td>
                <!-- Год -->
                <q-td key="year" class="text-center">
                  {{ props.row.publish_year }}
                </q-td>
              </q-tr>
            </template>
        </q-table>
        <div class="q-mt-sm text-caption text-white-7 text-right">
            По Вашему запросу найдено {{ pagination.rowsNumber }} книг
        </div>
      </div>
    </div>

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
                  <!-- Год издания -->
                  <div class="q-mb-md">
                    <span class="text-caption text-grey-6">Год издания:</span>
                    <div class="text-subtitle1">{{ infoDialog.book?.publish_year || '—' }}</div>
                  </div>
                  <!-- Информация о количестве томов и общем числе страниц -->
                  <div class="q-mb-md" v-if="infoDialog.book?.volumes_count && infoDialog.book?.total_pages">
                    <span class="text-caption text-grey-6">Объем:</span>
                    <div class="text-subtitle1">
                      Томов: {{ infoDialog.book.volumes_count }} · Всего страниц:  {{ infoDialog.book.total_pages }}
                    </div>
                  </div>
                  <div class="q-mb-md" v-else>
                    <span class="text-caption text-grey-6">Объем:</span>
                    <div class="text-subtitle1">Томов: - · Всего страниц: -</div>
                  </div>
                  <!-- ISBN книги -->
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
                <!-- Кнопка добавить книгу в коллекцию и кнопка закрыть -->
                <q-btn 
                  color="teal" 
                  label="Добавить в коллекцию" 
                  icon="add"
                  @click="openAddFromBookDialog(infoDialog.book)"
                />
                <q-btn
                  flat label="Закрыть"
                  color="teal" v-close-popup 
                />
              </q-card-actions>
            </q-card>
          </q-dialog>

          <!-- Диалог добавления книги в коллекцию -->
          <q-dialog v-model="dialog.show" persistent>
            <q-card style="min-width: 500px" class="glass-card">
              <q-card-section>
                <div class="text-h6">Добавить книгу в коллекцию</div>
              </q-card-section>

              <q-card-section>
                <q-form @submit.prevent="saveItem" class="q-gutter-md">
                  <!-- Автор (только для чтения) -->
                  <q-input
                    v-model="dialog.form.author.label"
                    label="Автор"
                    outlined
                    color="teal"
                    bg-color="rgba(0,0,0,0.2)"
                    readonly
                    disable
                  />

                  <!-- Книга (только для чтения) -->
                  <q-input
                    v-model="dialog.form.book.label"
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
                      label="Добавить"
                      :loading="dialog.loading"
                    />
                  </div>
                </q-form>
              </q-card-section>
            </q-card>
          </q-dialog>

            <!-- Диалог добавления/редактирования книги -->
          <q-dialog v-model="bookDialog.show" persistent maximized>
            <q-card class="glass-card">
              <!-- Шапка -->
              <q-card-section class="row items-center q-pb-none">
                <div class="text-h5">{{ bookDialog.isEdit ? 'Редактировать' : 'Новая' }} книга</div>
                <q-space />
                <q-btn icon="close" flat round dense v-close-popup />
              </q-card-section>

              <q-separator class="q-my-sm" />

              <!-- Тело с прокруткой -->
              <q-card-section class="scroll" style="max-height: calc(100vh - 200px);">
                <div class="row q-col-gutter-xl">
                  <!-- Левая колонка - Обложка -->
                  <div class="col-12 col-md-4">
                    <q-card flat class="glass-card">
                      <q-card-section>
                        <div class="text-h6 q-mb-md">Обложка</div>
                        
                        <!-- Превью обложки -->
                        <q-img
                          :src="previewUrl || 'https://cdn.quasar.dev/img/book-default.png'"
                          style="height: 300px; border-radius: 8px;"
                          class="q-mb-md"
                        >
                          <template v-slot:error>
                            <div class="absolute-full flex flex-center bg-grey-8">
                              <q-icon name="broken_image" size="64px" />
                            </div>
                          </template>
                        </q-img>

                        <!-- Кнопки управления обложкой -->
                        <div class="row q-gutter-sm">
                          <q-btn 
                            icon="cloud_upload" 
                            color="teal" 
                            label="Загрузить"
                            @click="triggerFileUpload"
                            class="col"
                          />
                          <q-btn 
                            v-if="previewUrl && previewUrl !== 'https://cdn.quasar.dev/img/book-default.png'"
                            icon="delete" 
                            color="negative" 
                            label="Удалить"
                            @click="removeCover"
                            class="col"
                          />
                        </div>
                        
                        <!-- Скрытый input для файла -->
                        <input 
                          type="file" 
                          ref="fileInput" 
                          style="display: none" 
                          accept="image/*"
                          @change="onFileSelected"
                        />
                      </q-card-section>
                    </q-card>
                  </div>

                  <!-- Правая колонка - Основная информация -->
                  <div class="col-12 col-md-8">
                    <q-card flat class="glass-card q-mb-md">
                      <q-card-section>
                        <div class="text-h6 q-mb-md">Основная информация</div>
                        
                        <q-form class="q-gutter-md">
                          <!-- Автор с поиском -->
                          <q-select
                            v-model="bookDialog.form.author"
                            :options="authorsOptions"
                            label="Автор *"
                            outlined
                            color="teal"
                            bg-color="rgba(0,0,0,0.2)"
                            :rules="[val => !!val || 'Выберите автора']"
                            use-input
                            input-debounce="300"
                            @filter="filterAuthors"
                            hint="Начните вводить фамилию автора"
                          >
                            <template v-slot:no-option>
                              <q-item>
                                <q-item-section class="text-grey">
                                  Нет результатов
                                </q-item-section>
                              </q-item>
                            </template>
                          </q-select>

                          <!-- Название книги -->
                          <q-input
                            v-model="bookDialog.form.title"
                            label="Название книги *"
                            outlined
                            color="teal"
                            bg-color="rgba(0,0,0,0.2)"
                            :rules="[val => !!val?.trim() || 'Введите название']"
                          />

                          <!-- Издательство -->
                          <q-select
                            v-model="bookDialog.form.publisher"
                            :options="publishersOptions"
                            label="Издательство *"
                            outlined
                            color="teal"
                            bg-color="rgba(0,0,0,0.2)"
                            :rules="[val => !!val || 'Выберите издательство']"
                            use-input
                            input-debounce="300"
                            @filter="filterPublishers"
                          />

                          <!-- Год и ISBN в одной строке -->
                          <div class="row q-col-gutter-md">
                            <div class="col-6">
                              <q-input
                                v-model="bookDialog.form.publish_year"
                                label="Год издания *"
                                outlined
                                color="teal"
                                bg-color="rgba(0,0,0,0.2)"
                                type="number"
                                :rules="[
                                  val => !!val || 'Введите год',
                                  val => val >= 1800 && val <= new Date().getFullYear() || 'Некорректный год'
                                ]"
                              />
                            </div>
                            <div class="col-6">
                              <q-input
                                v-model="bookDialog.form.isbn"
                                label="ISBN"
                                outlined
                                color="teal"
                                bg-color="rgba(0,0,0,0.2)"
                                mask="###-#-####-####-#"
                                hint="Формат: 978-5-699-12345-6"
                              />
                            </div>
                          </div>
                        </q-form>
                      </q-card-section>
                    </q-card>

                    <!-- Карточка с томами -->
                    <q-card flat class="glass-card">
                      <q-card-section>
                        <div class="row items-center q-mb-md">
                          <div class="text-h6">Тома</div>
                          <q-space />
                          <q-btn 
                            icon="add" 
                            color="teal" 
                            flat 
                            label="Добавить том"
                            @click="addVolume"
                          />
                        </div>

                        <!-- Список томов -->
                        <div v-for="(volume, index) in bookDialog.form.volumes" :key="index" class="q-mb-md">
                          <q-card flat class="bg-grey-9">
                            <q-card-section>
                              <div class="row items-center q-col-gutter-md">
                                <div class="col-5">
                                  <q-input
                                    v-model="volume.volume_number"
                                    label="Номер тома *"
                                    outlined
                                    dense
                                    color="teal"
                                    bg-color="rgba(0,0,0,0.2)"
                                    type="number"
                                    :rules="[val => !!val && val > 0 || 'Введите номер']"
                                  />
                                </div>
                                <div class="col-5">
                                  <q-input
                                    v-model="volume.pages"
                                    label="Количество страниц *"
                                    outlined
                                    dense
                                    color="teal"
                                    bg-color="rgba(0,0,0,0.2)"
                                    type="number"
                                    :rules="[val => !!val && val > 0 || 'Введите страницы']"
                                  />
                                </div>
                                <div class="col-2">
                                  <q-btn 
                                    icon="delete" 
                                    color="negative" 
                                    flat 
                                    dense 
                                    @click="removeVolume(index)"
                                  />
                                </div>
                              </div>
                            </q-card-section>
                          </q-card>
                        </div>

                        <!-- Подсказка если нет томов -->
                        <div v-if="!bookDialog.form.volumes.length" class="text-center text-grey-6 q-pa-md">
                          <q-icon name="info" size="24px" class="q-mr-sm" />
                          Добавьте хотя бы один том
                        </div>
                      </q-card-section>
                    </q-card>

                    <!-- Описание книги -->
                    <q-card flat class="glass-card q-mt-md">
                      <q-card-section>
                        <div class="text-h6 q-mb-md">Описание</div>
                        <q-input
                          v-model="bookDialog.form.description"
                          label="Описание книги"
                          outlined
                          color="teal"
                          bg-color="rgba(0,0,0,0.2)"
                          type="textarea"
                          rows="5"
                          autogrow
                        />
                      </q-card-section>
                    </q-card>
                  </div>
                </div>
              </q-card-section>

              <q-separator />

              <!-- Футер с кнопками -->
              <q-card-actions align="right" class="q-pa-md">
                <q-btn flat label="Отмена" v-close-popup />
                <q-btn 
                  type="submit" 
                  color="teal" 
                  :label="bookDialog.isEdit ? 'Сохранить изменения' : 'Создать книгу'"
                  :loading="bookDialog.loading"
                  @click="saveBook"
                />
              </q-card-actions>
            </q-card>
          </q-dialog>

          <ErrorNotification 
          v-model="showError" 
          :message="errorMessage"
          />
  </q-page>
</template>




<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useAuthStore } from 'src/stores/auth'
import { useQuasar } from 'quasar'
import { useRoute } from 'vue-router'
import ErrorNotification from 'components/ErrorNotification.vue' // Импортируем шаблон ошибки

const $q = useQuasar()
const books = ref([])
const authStore = useAuthStore()
const route = useRoute()

// Добавляем состояния ошибок
const showError = ref(false)
const errorMessage = ref('')


const pagination = ref({
  page: 1,
  rowsPerPage: 10,
  rowsNumber: 0,
  sortBy: undefined,
  descending: false
})
const searchQuery = ref('')


const bookDialog = ref({
  show: false,
  isEdit: false,
  loading: false,
  form: {
    id: null,
    title: '',
    author: null,
    publisher: null,
    publish_year: new Date().getFullYear(),
    isbn: '',
    description: '',
    cover: null,
    volumes: []  // массив томов
  }
})

// Опции для селектов
const authorsOptions = ref([])
const publishersOptions = ref([])
const allAuthors = ref([])  // полный список для фильтрации
//const allPublishers = ref([])  // полный список для фильтрации

// Превью обложки
const previewUrl = ref('')
const fileInput = ref(null)
const selectedFile = ref(null)

// Чередование цветов в строках таблицы
const evenRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.4)',
}
const oddRowStyle = {
  backgroundColor: 'rgba(10, 50, 40, 0.1)'
}

const conditionOptions = [
  { label: 'Новая', value: 1 },
  { label: 'Хорошее', value: 2 },
  { label: 'Удовлетворительное', value: 3 },
  { label: 'Плохое', value: 4 }
]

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
    name: 'cover',
    label: 'Обложка',
    field: 'cover',
    align: 'center',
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
    name: 'publisher',
    label: 'Издательство',
    field: 'publisher',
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
async function loadBooks() {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/books/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  // Добавляем фильтр по автору из URL
  const authorId = route.query.author
  if (authorId) {
    url += `&author=${authorId}`
  }
  
  // Добавляем поиск
  if (searchQuery.value) {
    url += `&search=${encodeURIComponent(searchQuery.value)}`
  }
  
  // Добавляем сортировку
  if (sortBy) {
    const fieldMap = {
      'author': 'author__last_name',
      'publisher': 'publisher__name',
      'year': 'publish_year',
      'title': 'title'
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
    const data = await response.json()
    books.value = data.results
    pagination.value.rowsNumber = data.count
  } catch (err) {
    console.error('Ошибка загрузки книг:', err)
    errorMessage.value = 'Ошибка загрузки книг'
    showError.value = true
  }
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

// ==================== ДОБАВЛЕНИЕ ИЗ КНИГИ ====================

// ==================== ДИАЛОГ ДОБАВЛЕНИЯ ====================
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
    condition: 'Хорошее',
    notes: ''
  }
})

// ==================== МЕТОД ДОБАВЛЕНИЯ ИЗ КНИГИ ====================
function openAddFromBookDialog(book) {
  // Закрываем инфо-диалог
  infoDialog.value.show = false
  
  // Открываем диалог добавления с предзаполненными полями
  dialog.value = {
    show: true,
    isEdit: false,
    loading: false,
    form: {
      id: null,
      author: {
        label: book.author,
        value: book.author_id  // если есть author_id
      },
      book: {
        label: book.title,
        value: book.id
      },
      book_title: book.title,
      acquired_date: new Date().toLocaleDateString('ru-RU'),
      condition: 2,
      notes: ''
    }
  }
}

// ==================== МЕТОД СОХРАНЕНИЯ ====================
async function saveItem() {
  dialog.value.loading = true
  
  try {
    if (dialog.value.isEdit) {
      // await updateItem()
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

  console.log('condition value:', dialog.value.form.condition)  // Добавь
  console.log('condition type:', typeof dialog.value.form.condition)  // Добавь
  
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
      // Не вызываем loadCollection() т.к. мы на странице книг
      $q.notify({
        type: 'positive',
        message: 'Книга добавлена в коллекцию'
      })
    } else {
      const error = await response.json()
      console.error('Server error:', error)
      errorMessage.value = 'Ошибка при добавлении'
      showError.value = true
    }
  } catch (err) {
    console.error('Failed to add:', err)
    errorMessage.value = 'Ошибка при добавлении'
    showError.value = true
  }
}


// Таймер автообновления
let refreshTimer = null
const refreshInterval = ref(30) // секунд, потом возьмем из профиля

function startAutoRefresh() {
  if (refreshTimer) clearInterval(refreshTimer)
  if (refreshInterval.value === 0) return
  
  refreshTimer = setInterval(() => {
    loadBooks()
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

// При загрузке читаем сохраненное значение
const savedInterval = localStorage.getItem('refreshInterval')
if (savedInterval) {
  refreshInterval.value = parseInt(savedInterval)
}

// Открыть диалог добавления
function openAddDialog() {
  bookDialog.value = {
    show: true,
    isEdit: false,
    loading: false,
    form: {
      id: null,
      title: '',
      author: null,
      publisher: null,
      publish_year: new Date().getFullYear(),
      isbn: '',
      description: '',
      cover: null,
      volumes: []  // начинаем с пустого массива
    }
  }
  previewUrl.value = ''
  selectedFile.value = null
  loadAuthorsForSelect()  // загружаем авторов
  loadPublishersForSelect()  // загружаем издательства
}

// Загрузка авторов для селекта
async function loadAuthorsForSelect() {
  try {
    const response = await fetch('/api/authors/?limit=1000')
    const data = await response.json()
    allAuthors.value = data.results
    authorsOptions.value = data.results.map(a => ({
      label: `${a.last_name} ${a.first_name} ${a.patronymic || ''}`.trim(),
      value: a.id
    }))
  } catch {
    errorMessage.value = 'Ошибка загрузки авторов'
    showError.value = true
  }
}

// Загрузка издательств для селекта
async function loadPublishersForSelect() {
  try {
    const response = await fetch('/api/publishers/?limit=1000')
    const data = await response.json()
    publishersOptions.value = data.results.map(p => ({
      label: p.name,
      value: p.id
    }))
  } catch {
    errorMessage.value = 'Ошибка загрузки издательств'
    showError.value = true
  }
}

// Фильтрация авторов при поиске
function filterAuthors(val, update) {
  update(() => {
    const needle = val.toLowerCase()
    authorsOptions.value = allAuthors.value
      .filter(a => {
        const fullName = `${a.last_name} ${a.first_name} ${a.patronymic || ''}`.toLowerCase()
        return fullName.includes(needle)
      })
      .map(a => ({
        label: `${a.last_name} ${a.first_name} ${a.patronymic || ''}`.trim(),
        value: a.id
      }))
  })
}

// Работа с томами
function addVolume() {
  bookDialog.value.form.volumes.push({
    volume_number: bookDialog.value.form.volumes.length + 1,
    pages: null
  })
}

function removeVolume(index) {
  bookDialog.value.form.volumes.splice(index, 1)
  // Перенумеровываем тома
  bookDialog.value.form.volumes.forEach((vol, idx) => {
    vol.volume_number = idx + 1
  })
}

// Работа с обложкой
function triggerFileUpload() {
  fileInput.value.click()
}

function onFileSelected(event) {
  const file = event.target.files[0]
  if (file) {
    selectedFile.value = file
    previewUrl.value = URL.createObjectURL(file)
  }
}

function removeCover() {
  selectedFile.value = null
  previewUrl.value = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

// Сохранение книги
async function saveBook() {
  // Валидация томов
  if (!bookDialog.value.form.volumes.length) {
    $q.notify({
      type: 'warning',
      message: 'Добавьте хотя бы один том'
    })
    return
  }

  bookDialog.value.loading = true
  
  try {
    console.log('publisher field:', bookDialog.value.form.publisher)
    console.log('publisher value:', bookDialog.value.form.publisher?.value)
    // Создаём FormData для отправки с файлом
    const formData = new FormData()
    formData.append('title', bookDialog.value.form.title)
    formData.append('author_id', bookDialog.value.form.author.value)
    formData.append('publisher_id', bookDialog.value.form.publisher.value)
    formData.append('publish_year', bookDialog.value.form.publish_year)
    if (bookDialog.value.form.isbn) {
      formData.append('isbn', bookDialog.value.form.isbn)
    }
    if (bookDialog.value.form.description) {
      formData.append('description', bookDialog.value.form.description)
    }
    if (selectedFile.value) {
      formData.append('cover', selectedFile.value)
    }
    
    // Отправляем книгу
    const bookResponse = await fetch('/api/books/', {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${authStore.token}`
      },
      body: formData
    })
    
    if (!bookResponse.ok) {
      throw new Error('Ошибка при создании книги')
    }
    
    const newBook = await bookResponse.json()
    
    // Создаём тома
    for (const volume of bookDialog.value.form.volumes) {
      await fetch('/api/volumes/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authStore.token}`
        },
        body: JSON.stringify({
          book: newBook.id,
          volume_number: volume.volume_number,
          pages: volume.pages
        })
      })
    }
    
    bookDialog.value.show = false
    await loadBooks()  // перезагружаем список книг
    $q.notify({
      type: 'positive',
      message: 'Книга успешно добавлена'
    })
    
  } catch (err) {
    console.error('Ошибка:', err)
    errorMessage.value = 'Ошибка при сохранении книги'
    showError.value = true
  } finally {
    bookDialog.value.loading = false
  }
}


onMounted(() => {
  const savedInterval = localStorage.getItem('refreshInterval')
  if (savedInterval) {
    refreshInterval.value = parseInt(savedInterval)
  }
  loadBooks()
  startAutoRefresh()
  
  // Если есть параметр book - открыть информацию о книге
  const bookId = route.query.book
  if (bookId) {
    // Найти книгу в списке или загрузить отдельно
    const book = books.value.find(b => b.id === parseInt(bookId))
    if (book) {
      openInfoDialog(book)
    } else {
      // Загрузить конкретную книгу
      fetch(`/api/books/${bookId}/`)
        .then(r => r.json())
        .then(book => openInfoDialog(book))
    }
  }
})

onUnmounted(() => {
  stopAutoRefresh()
})
</script>
