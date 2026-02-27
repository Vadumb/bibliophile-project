<template>
  <q-page class="row items-center justify-center">
    <div class="col-12 col-md-6 col-lg-4">
      <q-card class="q-pa-lg glass-card">
        <q-card-section>
          <div class="text-h5 text-center q-mb-md">Вход в систему</div>
          
          <q-form @submit.prevent="login" class="q-gutter-md">
            <q-input
              v-model="form.username"
              label="Логин"
              outlined
              color="white"
              :rules="[
                val => !!val || 'Введите логин',
                val => val.length >= 3 || 'Логин минимум 3 символа',
                val => val.length <= 150 || 'Логин максимум 150 символов'
                ]"
            />
            
            <q-input
              v-model="form.password"
              label="Пароль"
              type="password"
              outlined
              color="white"
              :rules="[
                val => !!val || 'Введите пароль',
                val => val.length >= 4 || 'Пароль минимум 4 символа',
                val => val.length <= 128 || 'Пароль максимум 128 символов'
                ]"
            />
            
            <!-- БЛОК ОШИБКИ -->
            <div v-if="error" class="text-negative text-center">
              {{ error }}
            </div>

            <div>
              <q-btn 
                label="Войти" 
                type="submit" 
                color="teal"
                class="full-width"
                :loading="loading"
              />
            </div>
          </q-form>
        </q-card-section>
      </q-card>
    </div>
  </q-page>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from 'src/stores/auth'

const router = useRouter()
const authStore = useAuthStore()
const error = ref('')

const form = ref({
  username: '',
  password: ''
})
const loading = ref(false)

async function login() {
  loading.value = true
  error.value = ''
  
  try {
    const response = await fetch('/api/token/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value)
    })
    
    if (!response.ok) {
      if (response.status === 401) {
        throw new Error('Неверный логин или пароль')
      } else {
        throw new Error(`Ошибка сервера: ${response.status}`)
      }
    }
    
    const data = await response.json()
    authStore.setToken(data.access, data.refresh)
    router.push('/profile')
    
  } catch (err) {
    error.value = err.message
    console.error('Login error:', err)
  } finally {
    loading.value = false
  }
}
</script>

