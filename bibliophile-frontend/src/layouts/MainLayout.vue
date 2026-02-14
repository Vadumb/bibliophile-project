<template>
  <q-layout view="lHh Lpr lFf" class="my-layout">
    <q-header elevated class="glass-header">
        <q-toolbar class="column items-start no-wrap">
          <!-- Верхняя строка: название -->
          <div class="row justify-center full-width">
            <div class="col-12 col-md-12 col-lg-10 col-xl-8">
              <q-toolbar-title class="text-left">
                <div class="club-title">
                  Клуб книголюбов им. Епифана Слюнявина
                </div>
              </q-toolbar-title>
            </div>
          </div>
          
          <!-- Нижняя строка: навигация и пользователь -->
          <div class="row justify-center full-width">
            <div class="col-12 col-md-12 col-lg-10 col-xl-8">
              <div class="row items-center justify-between full-width">
                <!-- Левая группа: кнопки таблиц -->
                <div class="q-gutter-x-md">
                  <q-btn flat label="Книги" to="/books" />
                  <q-btn flat label="Авторы" to="/authors" />
                  <q-btn flat label="Издательства" to="/publishers" />
                </div>

                <!-- Правая группа: пользователь -->
                <div class="q-gutter-x-md items-center">
                  <template v-if="authStore.isAuthenticated">
                    <span class="text-white">Привет, {{ authStore.user?.first_name || 'Мой белый господин' }}</span>
                    <q-btn flat label="Моя коллекция" to="/collection" />
                    <q-btn flat label="Профиль" to="/profile" />
                    <q-btn flat label="Выйти" @click="logout" />
                  </template>
                  
                  <template v-else>
                    <q-btn flat label="Войти" to="/login" />
                    <q-btn flat label="Регистрация" to="/register" />
                  </template>
                </div>
              </div>
            </div>
          </div>
        </q-toolbar>
    </q-header>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<style lang="sass">
.my-layout
  height: 100vh
  background-image: url("../assets/mystical.png")
  background-size: cover
  background-position: center
  background-repeat: repeat

.my-layout .q-page
  background: transparent !important

.club-title
    font-size: 2rem
    line-height: 2.5

</style>

<script setup>
import { useAuthStore } from 'src/stores/auth'

const authStore = useAuthStore()

function logout() {
  authStore.clearToken()
  window.location.href = '/'
}
</script>
