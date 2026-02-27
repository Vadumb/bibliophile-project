<template>
    <q-dialog v-model="show" persistent>
      <q-card class="glass-card" style="min-width: 400px">
        <!-- Красная полоска сверху -->
        <div class="bg-negative" style="height: 8px; border-radius: 4px 4px 0 0 "></div>
        
        <q-card-section class="row items-center q-pt-lg">
          <q-icon name="error" size="48px" color="negative" class="q-mr-md" />
          <div>
            <div class="text-h6 text-negative">Ошибка</div>
            <div class="text-body2 text-grey-6">{{ message }}</div>
          </div>
          <q-space />
          <q-btn icon="close" flat round dense v-close-popup />
        </q-card-section>
  
        <q-card-actions align="right" class="q-pa-md q-pt-none">
          <q-btn 
            flat 
            label="Понятно" 
            color="white" 
            v-close-popup
            class="q-px-md"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </template>
  
  <script setup>
  import { ref, watch } from 'vue'
  
  const props = defineProps({
    modelValue: Boolean,
    message: {
      type: String,
      default: 'Произошла неизвестная ошибка'
    }
  })
  
  const emit = defineEmits(['update:modelValue'])
  
  const show = ref(props.modelValue)
  
  watch(() => props.modelValue, (val) => {
    show.value = val
  })
  
  watch(show, (val) => {
    emit('update:modelValue', val)
  })
  </script>