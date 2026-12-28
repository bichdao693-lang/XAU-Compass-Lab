<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const state = ref('loading')
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const q = ref('')
const status = ref('')
const sentiment = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const data = await api.news({ page: page.value, page_size: pageSize, q: q.value, status: status.value, sentiment: sentiment.value })
    items.value = data.items || []
    total.value = data.total || 0
    state.value = 'populated'
  } catch (err) {
    error.value = err.message
    state.value = 'error'
  }
}

function search() {
  page.value = 1
  load()
}

function setPage(p) {
  page.value = p
  load()
}

onMounted(load)
</script>

<template>
  <section class="card">
    <div class="card__header">
      <div>
        <h3 class="card__title">新闻检索</h3>
        <p class="card__subtitle">支持关键词、处理状态与情感标签筛选，分页浏览</p>
      </div>
    </div>
    <form class="toolbar" @submit.prevent="search">
      <div class="field field--grow">
        <label class="field__label" for="news-q">关键词（标题 / 摘要）</label>
        <input id="news-q" v-model="q" class="input" type="search" placeholder="例如：美联储、通胀、降息" />
      </div>
      <div class="field">
        <label class="field__label" for="news-status">处理状态</label>
        <select id="news-status" v-model="status" class="input" @change="search">
          <option value="">全部</option>
          <option value="pending">待处理</option>
          <option value="analyzed">已分析</option>
          <option value="failed">分析失败</option>
        </select>
      </div>
      <div class="field">
        <label class="field__label" for="news-sentiment">情感标签</label>
        <select id="news-sentiment" v-model="sentiment" class="input" @change="search">
          <option value="">全部</option>
          <option value="positive">正面</option>
          <option value="neutral">中性</option>
          <option value="negative">负面</option>
        </select>
      </div>
      <button class="button button--primary" type="submit">搜索</button>
      <button class="button button--ghost" type="button" @click="q = ''; status = ''; sentiment = ''; search()">重置</button>
    </form>
  </section>

  <section class="card">
    <StatePanels :state="state" :error="error" @action="load">
      <template #default>
        <StatePanels :state="items.length ? 'populated' : 'empty'" title="没有匹配的新闻" description="可以调整关键词或筛选条件，也可以等采集任务写入新的新闻后重试。">
          <div class="list">
            <article v-for="item in items" :key="item.id" class="list-item">
              <h4 class="list-item__title">{{ item.title }}</h4>
              <p v-if="item.summary" class="list-item__body">{{ item.summary }}</p>
              <div class="list-item__meta">
                <span>{{ item.source_name || item.source_id || '未知来源' }}</span>
                <span>{{ formatDateTime(item.published_at) }}</span>
                <span class="chip chip--neutral">{{ item.status }}</span>
                <span v-if="item.sentiment" class="chip" :class="item.sentiment.label === 'negative' ? 'chip--negative' : ''">
                  {{ item.sentiment.label }} · {{ item.sentiment.score }}
                </span>
              </div>
              <div v-if="item.event_tags?.length" class="chip-row">
                <span v-for="tag in item.event_tags" :key="tag" class="chip chip--gold">{{ tag }}</span>
              </div>
            </article>
          </div>
        </StatePanels>
        <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
      </template>
    </StatePanels>
  </section>
</template>
