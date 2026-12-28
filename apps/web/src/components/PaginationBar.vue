<script setup>
defineProps({
  page: { type: Number, default: 1 },
  pageSize: { type: Number, default: 20 },
  total: { type: Number, default: 0 }
})
defineEmits(['update:page'])
</script>

<template>
  <div class="pagination" v-if="total > 0">
    <span class="pagination__info">共 {{ total }} 条 · 第 {{ page }} / {{ Math.max(1, Math.ceil(total / pageSize)) }} 页</span>
    <div class="button-row">
      <button class="button button--secondary button--sm" type="button" :disabled="page <= 1" @click="$emit('update:page', page - 1)">上一页</button>
      <button class="button button--secondary button--sm" type="button" :disabled="page * pageSize >= total" @click="$emit('update:page', page + 1)">下一页</button>
    </div>
  </div>
</template>
