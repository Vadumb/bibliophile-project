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
              <q-btn flat color="teal" label="Редактировать" icon="edit" />
            </div>
          </div>
  
          <!-- Карточка профиля -->
          <q-card class="glass-card q-pa-lg">
            <q-card-section>
              <div class="row items-center">
                <!-- Аватар (заглушка) -->
                <div class="col-auto">
                  <q-avatar size="80px" class="q-mr-md">
                    <img src="https://cdn.quasar.dev/img/boy-avatar.png">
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
                      <q-item-label>{{ cityName || '—' }}</q-item-label>
                    </q-item-section>
                  </q-item>
                </div>
                
                <div class="col-12">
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
                    <div class="text-h4 text-teal">42</div>
                    <div class="text-caption">Всего книг</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col-12 col-md-4">
                <q-card class="glass-card">
                  <q-card-section class="text-center">
                    <div class="text-h4 text-teal">12</div>
                    <div class="text-caption">Новых в этом году</div>
                  </q-card-section>
                </q-card>
              </div>
              <div class="col-12 col-md-4">
                <q-card class="glass-card">
                  <q-card-section class="text-center">
                    <div class="text-h4 text-teal">5</div>
                    <div class="text-caption">Любимых авторов</div>
                  </q-card-section>
                </q-card>
              </div>
            </div>
          </div>
        </div>
      </div>
    </q-page>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue'
  import { useAuthStore } from 'src/stores/auth'
  
  const authStore = useAuthStore()
  const cityName = ref('')
  
  // Загружаем название города
  onMounted(async () => {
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
  })
  </script>