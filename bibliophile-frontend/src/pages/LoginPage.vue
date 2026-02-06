<template>
    <q-page class="flex flex-center">
      <q-card style="width: 400px">
        <q-card-section>
          <div class="text-h6">Авторизация</div>
        </q-card-section>
        
        <q-card-section>
          <q-form @submit="onSubmit">
            <q-input
              v-model="username"
              label="Логин"
              :rules="[val => !!val || 'Введите логин']"
            />
            
            <q-input
              v-model="password"
              label="Пароль"
              type="password"
              :rules="[val => !!val || 'Введите пароль']"
            />
            
            <q-btn 
              type="submit" 
              color="primary" 
              label="Войти" 
              class="full-width q-mt-md"
            />
          </q-form>
        </q-card-section>
      </q-card>
    </q-page>
  </template>
  
  <script setup>
  import { ref } from 'vue'
  //import { useQuasar } from 'quasar'
  
  //const $q = useQuasar()
  const username = ref('')
  const password = ref('')
  
  const onSubmit = async () => {
    console.log('Логин:', username.value, 'Пароль:', password.value)
  }
  </script>