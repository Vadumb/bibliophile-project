<template>
    <q-page padding>
      <div class="row justify-center">
        <div class="col-12 col-md-10 col-lg-8 col-xl-6">
          <!-- Шапка профиля -->
          <div class="row items-center q-mb-lg">
            <div class="col">
              <h4 class="q-my-none">Мой профиль</h4>
            </div>
            <div class="col-auto">
              <q-btn flat color="teal" label="Редактировать" icon="edit" @click="openEditDialog" />
            </div>
          </div>
  
          <!-- Карточка профиля -->
          <q-card class="glass-card q-pa-lg">
            <q-card-section>
              <div class="row items-center">
                <!-- Аватар (заглушка) -->
                <div class="col-auto">
                  <q-avatar size="80px" class="q-mr-md cursor-pointer" @click="openAvatarDialog">
                    <img :src="currentAvatarUrl">
                    <q-badge floating color="teal" rounded>
                      <q-icon name="edit" size="xs" />
                    </q-badge>
                  </q-avatar>
                </div>
                
                <!-- Имя и роль -->
                <div class="col">
                  <div class="text-h5">
                    {{ authStore.user?.last_name }} {{ authStore.user?.first_name }}
                  </div>
                  <div class="text-subtitle1 text-grey-6">
                    {{ authStore.user?.bibliophile ? 'Книголюб' : 'Администратор' }}
                  </div>
                  <div class="text-caption text-grey-7">
                    @{{ authStore.user?.username }}
                  </div>
                </div>
              </div>
            </q-card-section>
  
            <q-separator class="q-my-md" />
  
            <!-- Детальная информация -->
            <q-card-section>
              <div class="text-h6 q-mb-md">Личная информация</div>
              
              <div class="row q-col-gutter-md">
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="email" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Email</q-item-label>
                      <q-item-label>{{ authStore.user?.email || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="phone" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Телефон</q-item-label>
                      <q-item-label>{{ authStore.user?.bibliophile?.phone || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="wc" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Пол</q-item-label>
                      <q-item-label>
                        {{
                          authStore.user?.bibliophile?.gender === 'M' ? 'Мужской' :
                          authStore.user?.bibliophile?.gender === 'F' ? 'Женский' :
                          authStore.user?.bibliophile?.gender === 'C' ? 'Кот' : '—'
                        }}
                      </q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="cake" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Год рождения</q-item-label>
                      <q-item-label>{{ authStore.user?.bibliophile?.birth_year || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="event" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>В обществе с</q-item-label>
                      <q-item-label>{{ authStore.user?.bibliophile?.join_year || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="location_on" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Город</q-item-label>
                      <q-item-label>{{ authStore.user?.bibliophile?.city_name || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="home" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Адрес</q-item-label>
                      <q-item-label>{{ authStore.user?.bibliophile?.address || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>

                <!-- Настройки обновления -->
                <div class="col-12 col-md-6">
                  <q-item>
                    <q-item-section avatar>
                      <q-icon name="autorenew" color="teal" />
                    </q-item-section>
                    <q-item-section>
                      <q-item-label caption>Автообновление таблиц</q-item-label>
                      <q-item-label>
                        <q-select
                          v-model="refreshInterval"
                          :options="refreshOptions"
                          label="Интервал обновления"
                          outlined
                          color="teal"
                          bg-color="rgba(0,0,0,0.2)"
                          emit-value
                          map-options
                          dense
                          style="max-width: 200px"
                        />
                      </q-item-label>
                    </q-item-section>
                  </q-item>
                </div>


              </div>
            </q-card-section>
          </q-card>

          <!-- Статистика коллекции (только для книголюбов) -->
          <div v-if="authStore.user?.bibliophile" class="q-mt-lg">
            <div class="text-h6 q-mb-md">Моя коллекция</div>
            <div class="row q-col-gutter-md">
                <div class="col-12 col-md-4">
                  <q-card class="glass-card">
                    <q-card-section class="text-center">
                      <div class="text-h4 text-teal">{{ stats.totalBooks }}</div>
                      <div class="text-caption">Всего книг</div>
                    </q-card-section>
                  </q-card>
                </div>
                <div class="col-12 col-md-4">
                  <q-card class="glass-card">
                    <q-card-section class="text-center">
                      <div class="text-h4 text-teal">{{ stats.newThisYear }}</div>
                      <div class="text-caption">Новых в этом году</div>
                    </q-card-section>
                  </q-card>
                </div>
                <div class="col-12 col-md-4">
                  <q-card class="glass-card">
                    <q-card-section class="text-center">
                      <div class="text-h4 text-teal">{{ stats.totalAuthors }}</div>
                      <div class="text-caption">Авторов в коллекции</div>
                    </q-card-section>
                  </q-card>
                </div>
              </div>
          </div>
        </div>
      </div>
    </q-page>
    <!-- Диалог выбора аватара -->
    <q-dialog v-model="avatarDialog.show">
      <q-card class="glass-card" style="min-width: 500px">
        <q-card-section>
          <div class="text-h6">Выберите аватар</div>
        </q-card-section>

        <q-card-section>
          <div class="row q-col-gutter-md">
            <div v-for="av in avatars" :key="av.value" class="col-4">
              <q-card 
                flat 
                class="glass-card cursor-pointer text-center"
                :class="{ 'selected-avatar': avatarDialog.selected === av.value }"
                @click="avatarDialog.selected = av.value"
              >
                <q-card-section>
                  <q-avatar size="64px">
                    <img 
                      :src="av.icon" 
                      :key="av.value"
                      loading="lazy"
                    >
                  </q-avatar>
                  <div class="q-mt-sm">{{ av.label }}</div>
                </q-card-section>
              </q-card>
            </div>
          </div>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn flat label="Отмена" v-close-popup />
          <q-btn color="teal" label="Сохранить" @click="saveAvatar" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- Диалог редактирования профиля -->
    <q-dialog v-model="editDialog.show" persistent>
      <q-card style="min-width: 500px" class="glass-card">
        <q-card-section>
          <div class="text-h6">Редактирование профиля</div>
        </q-card-section>

        <q-card-section>
          <q-form @submit.prevent="saveProfile" class="q-gutter-md">


            <!-- Пол и год рождения -->
              <div class="col-6">
                <q-select
                  v-model="editDialog.form.gender"
                  :options="genderOptions"
                  label="Пол"
                  outlined
                  color="teal"
                  bg-color="rgba(0,0,0,0.2)"
                  emit-value
                  map-options
                />
              </div>
              <div class="col-6">
                <q-input
                  v-model="editDialog.form.birth_year"
                  label="Год рождения"
                  outlined
                  color="teal"
                  bg-color="rgba(0,0,0,0.2)"
                  type="number"
                />
              </div>
            
            <!-- Город -->
            <q-select
              v-model="editDialog.form.city"
              :options="cities"
              label="Город"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
              clearable
            />

            <!-- Адрес -->
            <q-input
              v-model="editDialog.form.address"
              label="Адрес"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
            />

            <!-- Телефон -->
            <q-input
              v-model="editDialog.form.phone"
              label="Телефон"
              outlined
              color="teal"
              bg-color="rgba(0,0,0,0.2)"
            />

            <div class="row justify-end q-gutter-sm">
              <q-btn flat label="Отмена" v-close-popup />
              <q-btn 
                type="submit" 
                color="teal" 
                label="Сохранить"
                :loading="editDialog.loading"
              />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </q-dialog>
  </template>
  
<style lang="sass">
.selected-avatar
  border: 2px solid #009688
  background: rgba(0, 150, 136, 0.1)
</style>

<script setup>
  import { ref, onMounted, watch, computed } from 'vue'
  import { useAuthStore } from 'src/stores/auth'
  import { useQuasar } from 'quasar'


  const $q = useQuasar()
  const authStore = useAuthStore()
  const cityName = ref('')
  
  const refreshInterval = ref(30)
  const refreshOptions = [
    { label: 'Не обновлять', value: 0 },
    { label: '10 секунд', value: 10 },
    { label: '30 секунд', value: 30 },
    { label: '60 секунд', value: 60 },
    { label: '5 минут', value: 300 }
  ]

  const avatarDialog = ref({
  show: false,
  selected: authStore.user?.bibliophile?.avatar || '/media/avatars/man.png'
  })

  // Добавляем выбор аватарок для профиля
  const avatars = [
  { label: 'Медвед', value: 'bear.png', icon: '/media/avatars/bear.png' },
  { label: 'Горилла', value: 'gorilla.png', icon: '/media/avatars/gorilla.png' },
  { label: 'Собака', value: 'dog.png', icon: '/media/avatars/dog.png' },
  { label: 'Мужчина', value: 'man.png', icon: '/media/avatars/man.png' },
  { label: 'Ребенок', value: 'woman.png', icon: '/media/avatars/woman.png' },
  { label: 'Женщина', value: 'nigger_woman.png', icon: '/media/avatars/nigger_woman.png' },
  { label: 'Пингвин', value: 'penguin.png', icon: '/media/avatars/penguin.png' },
  { label: 'Пёс', value: 'red_dog.png', icon: '/media/avatars/red_dog.png' },
  { label: 'Сурикат', value: 'meerkat.png', icon: '/media/avatars/meerkat.png' },
  ]

  // Состояния диалога редактирования профиля
  const editDialog = ref({
  show: false,
  loading: false,
  form: {
    email: '',
    first_name: '',
    last_name: '',
    gender: null,
    birth_year: null,
    phone: '',
    address: '',
    city: null
  }
})

// Опции для пола
const genderOptions = [
  { label: 'Мужской', value: 'M' },
  { label: 'Женский', value: 'F' },
  { label: 'Кот', value: 'C' }
]

// Состояния для статистики по книгам и авторам
const stats = ref({
  totalBooks: 0,
  newThisYear: 0,
  totalAuthors: 0
})


// Города (загрузим при открытии)
const cities = ref([])

// Следим за изменением интервала и сохраняем
watch(refreshInterval, (newVal) => {
    localStorage.setItem('refreshInterval', newVal.toString())
  })

  // При загрузке читаем сохраненное значение
  const savedInterval = localStorage.getItem('refreshInterval')
  if (savedInterval) {
    refreshInterval.value = parseInt(savedInterval)
  }

  const currentAvatarUrl = computed(() => {
  const avatar = authStore.user?.bibliophile?.avatar || 'boy-avatar.png'
  return `/media/avatars/${avatar}`
  })

  function openAvatarDialog() {
    avatarDialog.value.show = true
    avatarDialog.value.selected = authStore.user?.bibliophile?.avatar || 'boy-avatar.png'
  }

  async function saveAvatar() {
    try {
      const response = await fetch(`/api/bibliophiles/${authStore.user.bibliophile.id}/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${authStore.token}`
        },
        body: JSON.stringify({ avatar: avatarDialog.value.selected })
      })
      
      if (response.ok) {
        const updated = await response.json()
        // Обновляем данные в сторе
        authStore.user.bibliophile.avatar = updated.avatar
        avatarDialog.value.show = false
        $q.notify({ type: 'positive', message: 'Аватар обновлён' })
      }
    } catch (err) {
      console.error('Ошибка:', err)
      $q.notify({ type: 'negative', message: 'Ошибка при сохранении' })
    }
}

//Метод открытия диалога редактирования профиля
function openEditDialog() {
  const bibl = authStore.user?.bibliophile || {}
  
  editDialog.value = {
    show: true,
    loading: false,
    form: {
      gender: bibl.gender ? { 
        label: genderOptions.find(g => g.value === bibl.gender)?.label, 
        value: bibl.gender 
      } : null,
      birth_year: bibl.birth_year || null,
      phone: bibl.phone || '',
      address: bibl.address || '',
      city: bibl.city ? { 
        label: bibl.city_name, 
        value: bibl.city 
      } : null
    }
  }
  loadCities()
}

// Метод загрузки городов
async function loadCities() {
  try {
    const response = await fetch('/api/cities/?limit=1000')
    const data = await response.json()
    cities.value = data.results.map(c => ({
      label: c.name,
      value: c.id
    }))
  } catch (err) {
    console.error('Ошибка загрузки городов:', err)
  }
}

// Метод созранения профиля после редактирования
async function saveProfile() {
  editDialog.value.loading = true
  
  try {
    // Данные только для Bibliophile
    const biblData = {
      gender: editDialog.value.form.gender?.value,
      birth_year: editDialog.value.form.birth_year,
      phone: editDialog.value.form.phone,
      address: editDialog.value.form.address,
      city: editDialog.value.form.city?.value
    }
    
    // Обновляем только Bibliophile
    const response = await fetch(`/api/bibliophiles/${authStore.user.bibliophile.id}/`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${authStore.token}`
      },
      body: JSON.stringify(biblData)
    })
    
    if (response.ok) {
      const updated = await response.json()
      // Обновляем данные в сторе
      authStore.user.bibliophile = updated
      
      editDialog.value.show = false
      $q.notify({ type: 'positive', message: 'Профиль обновлён' })
    }
  } catch (err) {
    console.error('Ошибка:', err)
    $q.notify({ type: 'negative', message: 'Ошибка при сохранении' })
  } finally {
    editDialog.value.loading = false
  }
}

async function loadStats() {
  try {
    // 1. Всего книг в коллекции
    const collectionResponse = await fetch('/api/collections/?limit=1', {
      headers: { 'Authorization': `Bearer ${authStore.token}` }
    })
    const collectionData = await collectionResponse.json()
    stats.value.totalBooks = collectionData.count || 0
    
    // 2. Новых в этом году
    const currentYear = new Date().getFullYear()
    
    const newThisYearResponse = await fetch(
    `/api/collections/?acquired_date__year=${currentYear}&limit=1`, 
    { headers: { 'Authorization': `Bearer ${authStore.token}` } }
    )

    const newThisYearData = await newThisYearResponse.json()
    stats.value.newThisYear = newThisYearData.count || 0
    
    // 3. Уникальные авторы в коллекции
    // Получаем все книги из коллекции (с пагинацией по 100)
    let allAuthors = new Set()
    let page = 1
    const pageSize = 100
    
    while (true) {
      const response = await fetch(
        `/api/collections/?limit=${pageSize}&offset=${(page-1)*pageSize}`,
        { headers: { 'Authorization': `Bearer ${authStore.token}` } }
      )
      const data = await response.json()
      
      if (!data.results.length) break
      
      data.results.forEach(item => {
        if (item.book?.author) {
          allAuthors.add(item.book.author)
        }
      })
      
      if (data.results.length < pageSize) break
      page++
    }
    
    stats.value.totalAuthors = allAuthors.size
    
  } catch (err) {
    console.error('Ошибка загрузки статистики:', err)
  }
}

  // Загружаем название города
  onMounted(async () => {
    const savedInterval = localStorage.getItem('refreshInterval')
    const cityId = authStore.user?.bibliophile?.city
    if (cityId) {
      try {
        const response = await fetch(`/api/cities/${cityId}/`)
        const data = await response.json()
        cityName.value = data.name
      } catch (err) {
        console.error('Failed to load city:', err)
      }
    }
    if (savedInterval) {
    refreshInterval.value = parseInt(savedInterval)
    }
    // Загружаем статистику
    await loadStats()
  })
  </script>