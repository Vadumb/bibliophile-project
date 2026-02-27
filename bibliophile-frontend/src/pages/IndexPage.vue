<template>
  <q-page padding>
    <div class="row justify-center">
      <div class="col-12 col-md-10 col-lg-8">
      <!-- Hero секция -->
      <div class="text-center q-mb-xl">
        <q-card class="glass-card q-pa-sm">
          <h1 class="text-h2 text-white q-mb-md">Клуб книголюбов "Абзац"</h1>
          <h2 class="text-h5 text-grey-6 q-mb-md">им. Епифана Слюнявина</h2>
          <p class="text-body1 text-white q-mb-md">
            Место, где книголюбы собирают свои коллекции,<br>
            делятся впечатлениями и открывают новых авторов
          </p>
          
          <!-- Кнопки в зависимости от авторизации -->
          <div v-if="!authStore.isAuthenticated" class="q-gutter-md">
            <q-btn color="teal" label="Войти" to="/login" size="large" />
            <q-btn outline color="teal" label="Регистрация" to="/register" size="large" />
          </div>
          <div v-else>
            <q-btn color="teal" label="Моя коллекция" to="/collection" size="large" />
          </div>
        </q-card>
      </div>

        <!-- Статистика -->
        <div class="row q-col-gutter-md q-mb-xl">
          <div class="col-6 col-md-3">
            <q-card class="glass-card text-center">
              <q-card-section>
                <div class="text-h4 text-teal">{{ stats.books }}</div>
                <div class="text-caption">Книг в каталоге</div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-6 col-md-3">
            <q-card class="glass-card text-center">
              <q-card-section>
                <div class="text-h4 text-teal">{{ stats.authors }}</div>
                <div class="text-caption">Авторов</div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-6 col-md-3">
            <q-card class="glass-card text-center">
              <q-card-section>
                <div class="text-h4 text-teal">{{ stats.publishers }}</div>
                <div class="text-caption">Издательств</div>
              </q-card-section>
            </q-card>
          </div>
          <div class="col-6 col-md-3">
            <q-card class="glass-card text-center">
              <q-card-section>
                <div class="text-h4 text-teal">{{ stats.bibliophiles }}</div>
                <div class="text-caption">Книголюбов</div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <!-- Последние книги -->
        <h3 class="text-h5 q-mb-md">Последние поступления</h3>
        <div class="row q-col-gutter-md q-mb-xl">
          <div v-for="book in recentBooks" :key="book.id" class="col-6 col-md-4 col-lg-2">
            <q-card class="glass-card cursor-pointer" @click="goToBook(book.id)">
              <q-img
                :src="book.cover_url || 'https://cdn.quasar.dev/img/book-default.png'"
                style="height: 150px"
              >
                <template v-slot:error>
                  <div class="absolute-full flex flex-center bg-grey-8">
                    <q-icon name="book" size="32px" />
                  </div>
                </template>
              </q-img>
              <q-card-section class="q-pa-sm">
                <div class="text-weight-bold ellipsis">{{ book.title }}</div>
                <div class="text-caption ellipsis">{{ book.author }}</div>
              </q-card-section>
            </q-card>
          </div>
        </div>

        <!-- Случайная книга -->
        <div class="text-center q-mt-sm">
          <q-btn
            color="teal"
            icon="casino"
            label="Мне повезёт"
            size="large"
            @click="getRandomBook"
          />
        </div>
      </div>
    </div>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from 'src/stores/auth'
import { useQuasar } from 'quasar'

const $q = useQuasar()
const router = useRouter()
const authStore = useAuthStore()

const stats = ref({
  books: 0,
  authors: 0,
  publishers: 0,
  bibliophiles: 0
})

const recentBooks = ref([])

async function loadStats() {
  try {
    const [books, authors, publishers, bibliophiles] = await Promise.all([
      fetch('/api/books/?limit=1').then(r => r.json()),
      fetch('/api/authors/?limit=1').then(r => r.json()),
      fetch('/api/publishers/?limit=1').then(r => r.json()),
      fetch('/api/bibliophiles/?limit=1', {
        headers: authStore.token ? { 'Authorization': `Bearer ${authStore.token}` } : {}
      }).then(r => r.json())
    ])
    
    stats.value = {
      books: books.count || 0,
      authors: authors.count || 0,
      publishers: publishers.count || 0,
      bibliophiles: bibliophiles.count || 0
    }
  } catch (err) {
    console.error('Ошибка загрузки статистики:', err)
  }
}

async function loadRecentBooks() {
  try {
    const response = await fetch('/api/books/?limit=6&ordering=-id')
    const data = await response.json()
    recentBooks.value = data.results || []
  } catch (err) {
    console.error('Ошибка загрузки книг:', err)
  }
}

async function getRandomBook() {
  try {
    const response = await fetch('/api/books/?limit=1')
    const data = await response.json()
    if (data.count > 0) {
      const randomOffset = Math.floor(Math.random() * data.count)
      const randomResponse = await fetch(`/api/books/?limit=1&offset=${randomOffset}`)
      const randomData = await randomResponse.json()
      if (randomData.results?.[0]) {
        router.push(`/books?book=${randomData.results[0].id}`)
      }
    }
  } catch (err) {
    console.error('Ошибка при поиске случайной книги', err)
    $q.notify({ type: 'negative', message: 'Не удалось найти случайную книгу' })
  }
}

function goToBook(bookId) {
  router.push(`/books?book=${bookId}`)
}

onMounted(() => {
  loadStats()
  loadRecentBooks()
})
</script>