<template>
  <q-page class="row items-center justify-center">
    <div class="col-12 col-md-8 col-lg-6">
      <q-card class="q-pa-lg glass-card">
        <q-card-section>
          <div class="text-h5 text-center q-mb-md">Регистрация книголюба</div>
          
          <q-form @submit.prevent="register" class="q-gutter-md">
            <!-- Основные поля пользователя -->
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-6">
                <q-input
                  v-model="form.username"
                  label="Логин*"
                  outlined
                  color="white"
                  :rules="[
                    val => !!val || 'Обязательное поле',
                    val => val.length >= 3 || 'Минимум 3 символа'
                  ]"
                />
              </div>
              <div class="col-12 col-md-6">
                <q-input
                  v-model="form.email"
                  label="Email"
                  type="email"
                  outlined
                  color="white"
                  :rules="[
                    val => !val || /.+@.+\..+/.test(val) || 'Некорректный email'
                  ]"
                />
              </div>
            </div>
            
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-4">
                <q-input
                  v-model="form.last_name"
                  label="Фамилия*"
                  outlined
                  color="white"
                  :rules="[val => !!val || 'Обязательное поле']"
                />
              </div>
              <div class="col-12 col-md-4">
                <q-input
                  v-model="form.first_name"
                  label="Имя*"
                  outlined
                  color="white"
                  :rules="[val => !!val || 'Обязательное поле']"
                />
              </div>
              <div class="col-12 col-md-4">
                <q-input
                  v-model="form.patronymic"
                  label="Отчество"
                  outlined
                  color="white"
                />
              </div>
            </div>
            
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-6">
                <q-input
                  v-model="form.password"
                  label="Пароль*"
                  type="password"
                  outlined
                  color="white"
                  :rules="[
                    val => !!val || 'Обязательное поле',
                    val => val.length >= 4 || 'Минимум 4 символа'
                  ]"
                />
              </div>
              <div class="col-12 col-md-6">
                <q-input
                  v-model="form.password2"
                  label="Повторите пароль*"
                  type="password"
                  outlined
                  color="white"
                  :rules="[
                    val => !!val || 'Обязательное поле',
                    val => val === form.password || 'Пароли не совпадают'
                  ]"
                />
              </div>
            </div>
            
            <q-separator class="q-my-md" />
            
            <!-- Поля Bibliophile -->
            <div class="text-subtitle1 q-mb-sm">Данные книголюба</div>
            
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-4">
                <q-select
                  v-model="form.gender"
                  label="Пол*"
                  :options="genderOptions"
                  outlined
                  color="white"
                  :rules="[val => !!val || 'Обязательное поле']"
                />
              </div>
              <div class="col-12 col-md-4">
                <!-- Селектор для выбора года рождения -->
                <q-select
                  v-model="form.birth_year"
                  label="Год рождения*"
                  :options="birthYears"
                  outlined
                  color="white"
                  :rules="[val => !!val || 'Обязательное поле']"
                />
              </div>
              
              <div class="col-12 col-md-4">
                  <!-- Селектор года вступления -->
                <q-select
                  v-model="form.join_year"
                  label="Год вступления*"
                  :options="joinYears"
                  outlined
                  color="white"
                  :rules="[val => !!val || 'Обязательное поле']"
                />
              </div>
            </div>
            
            <!-- Селекторы для выбора региона и города -->
            <div class="row q-col-gutter-md">
              <div class="col-12 col-md-6">
                <q-select
                  v-model="form.region"
                  label="Область"
                  :options="regions"
                  outlined
                  color="white"
                  clearable
                  :loading="loadingRegions"
                  @update:model-value="form.city = null"
                />
              </div>
              <div class="col-12 col-md-6">
                <q-select
                  v-model="form.city"
                  label="Город"
                  :options="cities"
                  outlined
                  color="white"
                  clearable
                  :disable="!form.region"
                  :loading="loadingCities"
                />
              </div>
              <div class="col-12">
                <q-input
                  v-model="form.address"
                  label="Улица, дом, квартира"
                  outlined
                  color="white"
                />
              </div>
            </div>
            
            <!-- Телефон -->
            <div class="col-12">
            <q-input
              v-model="form.phone"
              label="Телефон*"
              outlined
              color="white"
              :rules="[val => !!val || 'Обязательное поле']"
            />
            </div>
            <div v-if="error" class="text-negative text-center">
              {{ error }}
            </div>
            
            <div v-if="success" class="text-positive text-center">
              {{ success }}
            </div>
            
            <div>
              <q-btn 
                label="Зарегистрироваться" 
                type="submit" 
                color="teal" 
                class="full-width"
                :loading="loading"
              />
            </div>
            
            <div class="text-center">
              <q-btn flat label="Уже есть аккаунт? Войти" to="/login" />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from 'src/stores/auth'
import { watch } from 'vue'

const router = useRouter()
const authStore = useAuthStore()
const currentYear = new Date().getFullYear()
const regions = ref([])
const cities = ref([])
const loadingRegions = ref(false)
const loadingCities = ref(false)

const birthYears = computed(() => {
  return generateYears(1900, currentYear - 10) // Не моложе 10 лет
})

const joinYears = computed(() => {
  return generateYears(2000, currentYear) // Общество с 2000 года
})

const form = ref({
  // Поля пользователя
  username: '',
  email: '',
  first_name: '',
  last_name: '',
  patronymic: '',
  password: '',
  password2: '',
  
  // Поля книголюба
  gender: '',
  birth_year: '',
  join_year: '',
  phone: '',

  // Поля адреса
  region: null,
  city: null,
  address: ''
})

const genderOptions = [
  { label: 'Мужской', value: 'M' },
  { label: 'Женский', value: 'F' },
  { label: 'Кот', value: 'C' }
]

const loading = ref(false)
const error = ref('')
const success = ref('')

async function register() {
  loading.value = true
  error.value = ''
  success.value = ''
  
  try {

    // Создаём копию данных для отправки
    const submitData = {
      ...form.value,
      // Преобразуем объекты в значения
      gender: form.value.gender?.value,
      birth_year: form.value.birth_year?.value,
      join_year: form.value.join_year?.value,
      region: form.value.region?.value,
      city: form.value.city?.value
    }
    
    const response = await fetch('/api/register/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(submitData)
    })
    
    const text = await response.text()
    
    if (!response.ok) {
      throw new Error(text || 'Ошибка регистрации')
    }
    
    const data = JSON.parse(text)

    // Сохраняем токент для входа в систему
    authStore.setToken(data.access, data.refresh)
    
    success.value = 'Регистрация успешна! Перенаправляем...'
    setTimeout(() => {
      router.push('/profile')
    }, 1000)
    
  } catch (err) {
    console.error('Full error:', err)
    error.value = 'Ошибка регистрации'
  } finally {
    loading.value = false
  }
}

const generateYears = (startYear, endYear) => {
  const years = []
  for (let year = endYear; year >= startYear; year--) {
    years.push({ label: year.toString(), value: year })
  }
  return years
}


// Загружаем регионы при монтировании
async function loadRegions() {
  loadingRegions.value = true
  try {
    const response = await fetch('/api/regions/?limit=100')
    const data = await response.json()
    regions.value = data.results.map(r => ({
      label: r.name,
      value: r.id
    }))
  } catch (err) {
    console.error('Ошибка загрузки областей:', err)
  } finally {
    loadingRegions.value = false
  }
}

onMounted(() => {
  loadRegions()
})

// Загружаем города при выборе области
async function loadCitiesByRegion(regionId) {
  if (!regionId) {
    cities.value = []
    return
  }

    // Если regionId - объект, берем его value
  if (typeof regionId === 'object') {
    regionId = regionId.value
  }

  loadingCities.value = true
  try {
    const url = `/api/cities/?region=${regionId}&limit=200`
    
    const response = await fetch(url)
    const text = await response.text()
    
    const data = JSON.parse(text)
    cities.value = data.results.map(c => ({
      label: c.name,
      value: c.id
    }))
  } catch (err) {
    console.error('Ошибка загрузки городов:', err)
  } finally {
    loadingCities.value = false
  }
}

// Добавляем watcher на изменение области
watch(() => form.value.region, (newRegion) => {
  form.value.city = null // сбрасываем город
  loadCitiesByRegion(newRegion)
})

</script>