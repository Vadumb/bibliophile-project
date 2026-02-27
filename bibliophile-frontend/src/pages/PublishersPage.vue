<template>
    <q-page padding>
      <div class="row justify-center">
        <div class="col-12 col-md-10 col-lg-8 col-xl-6">
          <!-- Заголовок и поиск -->
          <div class="row items-center q-mb-md">
            <div class="col">
              <h4 class="q-my-none">Издательства</h4>
            </div>
            <div class="col-auto">
              <q-input 
                v-model="searchQuery"
                label="Поиск издательства..."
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
  
          <!-- Таблица издательств -->
          <q-table
            :rows="publishers"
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
                
                <!-- Название -->
                <q-td key="name" class="text-left">
                  <a 
                    href="#" 
                    class="text-weight-bold text-white" 
                    style="text-decoration: none;"
                    @click.prevent="openInfoDialog(props.row)"
                  >
                    {{ props.row.name }}
                  </a>
                </q-td>
                
                <!-- Город -->
                <q-td key="city" class="text-left">
                  {{ props.row.city_name || '—' }}
                </q-td>
                
                <!-- Регион -->
                <q-td key="region" class="text-left">
                  {{ props.row.region_name || '—' }}
                </q-td>
              </q-tr>
            </template>
          </q-table>
          <div class="q-mt-sm text-caption text-white-7 text-right">
            По Вашему запросу найдено {{ pagination.rowsNumber }} издательств
          </div>
        </div>
      </div>
  
      <!-- Диалог с информацией об издательстве -->
      <q-dialog v-model="infoDialog.show" persistent>
        <q-card class="glass-card" style="min-width: 500px; max-width: 700px;">
          <q-card-section class="row items-center">
            <div class="text-h5">{{ infoDialog.publisher?.name }}</div>
            <q-space />
            <q-btn icon="close" flat round dense v-close-popup />
          </q-card-section>
  
          <q-card-section class="q-gutter-md">
            <div class="row">
              <div class="col-6">
                <div class="text-caption text-grey-6">Город</div>
                <div>{{ infoDialog.publisher?.city_name || '—' }}</div>
              </div>
              <div class="col-6">
                <div class="text-caption text-grey-6">Регион</div>
                <div>{{ infoDialog.publisher?.region_name || '—' }}</div>
              </div>
            </div>
  
            <div class="row">
              <div class="col-6">
                <div class="text-caption text-grey-6">Год основания</div>
                <div>{{ infoDialog.publisher?.founded_year || '—' }}</div>
              </div>
              <div class="col-6">
                <div class="text-caption text-grey-6">Сайт</div>
                <div v-if="infoDialog.publisher?.website">
                  <a :href="infoDialog.publisher.website" target="_blank" class="text-weight-bold text-teal">{{ infoDialog.publisher.website }}</a>
                </div>
                <div v-else>—</div>
              </div>
            </div>
  
            <div class="row">
              <div class="col-6">
                <div class="text-caption text-grey-6">Телефон</div>
                <div>{{ infoDialog.publisher?.phone || '—' }}</div>
              </div>
              <div class="col-6">
                <div class="text-caption text-grey-6">Email</div>
                <div>{{ infoDialog.publisher?.email || '—' }}</div>
              </div>
            </div>
  
            <div v-if="infoDialog.publisher?.description">
              <div class="text-caption text-grey-6">Описание</div>
              <div class="text-body2 bg-opacity-20 q-pa-sm rounded">
                {{ infoDialog.publisher.description }}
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
import { ref, onMounted } from 'vue'
import ErrorNotification from 'components/ErrorNotification.vue'

const publishers = ref([])
const searchQuery = ref('')

// Добавляем состояния
const showError = ref(false)
const errorMessage = ref('')

const pagination = ref({
  page: 1,
  rowsPerPage: 10,
  rowsNumber: 0,
  sortBy: 'name',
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
  { name: 'name', label: 'Название', field: 'name', align: 'left', sortable: true },
  { name: 'city', label: 'Город', field: 'city_name', align: 'left', sortable: true },
  { name: 'region', label: 'Регион', field: 'region_name', align: 'left', sortable: true }
]

const infoDialog = ref({
  show: false,
  publisher: null
})

function openInfoDialog(publisher) {
  infoDialog.value = {
    show: true,
    publisher: publisher
  }
}

async function loadPublishers() {
  const { page, rowsPerPage, sortBy, descending } = pagination.value
  
  let url = `/api/publishers/?limit=${rowsPerPage}&offset=${(page - 1) * rowsPerPage}`
  
  if (searchQuery.value) {
    url += `&search=${encodeURIComponent(searchQuery.value)}`
  }
  
  if (sortBy) {
    const fieldMap = {
      'name': 'name',
      'city': 'city__name',
      'region': 'city__region__name'
    }
    const field = fieldMap[sortBy] || sortBy
    const ordering = descending ? `-${field}` : field
    url += `&ordering=${ordering}`
  }
  
  try {
    const response = await fetch(url)
    const data = await response.json()
    publishers.value = data.results
    pagination.value.rowsNumber = data.count
  } catch (err) {
    console.error('Ошибка загрузки издательств:', err)
    errorMessage.value = 'Ошибка загрузки издательств'
    showError.value = true
  }
}

function onSearch() {
  pagination.value.page = 1
  loadPublishers()
}

function onRequest({ pagination: newPagination }) {
  pagination.value = { ...pagination.value, ...newPagination }
  loadPublishers()
}


onMounted(() => {
  loadPublishers()
})
</script>