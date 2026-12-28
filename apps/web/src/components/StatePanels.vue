<script setup>
defineProps({
  state: { type: String, default: 'populated' },
  title: { type: String, default: '暂无数据' },
  description: { type: String, default: '' },
  actionLabel: { type: String, default: '' },
  error: { type: String, default: '' }
})
defineEmits(['action'])
</script>

<template>
  <div v-if="state === 'loading'" class="state-card" role="status" aria-live="polite">
    <div style="width:100%;max-width:480px">
      <div class="skeleton skeleton--text" style="width:65%"></div>
      <div class="skeleton skeleton--block"></div>
      <div class="skeleton skeleton--text" style="width:45%;margin-top:16px;margin-bottom:0"></div>
    </div>
  </div>

  <div v-else-if="state === 'error'" class="state-card" role="alert">
    <div class="state-card__icon" aria-hidden="true">!</div>
    <h3 class="state-card__title">加载失败</h3>
    <p class="state-card__desc">{{ error || '服务暂时不可用，请稍后重试，或检查后端服务与数据源配置。' }}</p>
    <button class="button button--secondary" type="button" @click="$emit('action')">重新加载</button>
  </div>

  <div v-else-if="state === 'empty'" class="state-card">
    <div class="state-card__icon" aria-hidden="true">◇</div>
    <h3 class="state-card__title">{{ title }}</h3>
    <p class="state-card__desc">{{ description || '数据采集或策略运行后，这里会显示相应记录。' }}</p>
    <button v-if="actionLabel" class="button button--primary" type="button" @click="$emit('action')">{{ actionLabel }}</button>
  </div>

  <slot v-else />
</template>
