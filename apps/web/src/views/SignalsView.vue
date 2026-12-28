<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime, formatNumber } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const state = ref('loading')
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const direction = ref('')
const q = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const data = await api.signals({ page: page.value, page_size: pageSize, direction: direction.value, q: q.value })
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
        <h3 class="card__title">信号筛选</h3>
        <p class="card__subtitle">按方向与信号依据检索策略输出</p>
      </div>
    </div>
    <form class="toolbar" @submit.prevent="search">
      <div class="field field--grow">
        <label class="field__label" for="sig-q">依据关键词</label>
        <input id="sig-q" v-model="q" class="input" type="search" placeholder="例如：sentiment_mean、thresholds_not_met" />
      </div>
      <div class="field">
        <label class="field__label" for="sig-dir">方向</label>
        <select id="sig-dir" v-model="direction" class="input" @change="search">
          <option value="">全部</option>
          <option value="BUY">BUY 做多</option>
          <option value="SELL">SELL 做空</option>
          <option value="HOLD">HOLD 观望</option>
        </select>
      </div>
      <button class="button button--primary" type="submit">搜索</button>
      <button class="button button--ghost" type="button" @click="q = ''; direction = ''; search()">重置</button>
    </form>
  </section>

  <section class="card">
    <StatePanels :state="state" :error="error" @action="load">
      <template #default>
        <StatePanels :state="items.length ? 'populated' : 'empty'" title="还没有策略信号" description="策略任务运行后会在这里生成带特征依据的信号记录。">
          <div class="table-wrap">
            <table class="table">
              <thead>
                <tr>
                  <th>时间</th>
                  <th>策略</th>
                  <th>方向</th>
                  <th>强度 / 置信度</th>
                  <th>信号价</th>
                  <th>依据</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in items" :key="item.id">
                  <td>{{ formatDateTime(item.signal_time) }}</td>
                  <td>{{ item.strategy_name }}</td>
                  <td>
                    <span class="chip" :class="item.direction === 'SELL' ? 'chip--negative' : 'chip--gold'">{{ item.direction }}</span>
                  </td>
                  <td>{{ formatNumber(item.strength, 3) }} / {{ formatNumber(item.confidence, 3) }}</td>
                  <td>{{ formatNumber(item.price_at_signal, 4) }}</td>
                  <td>{{ item.reasoning }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </StatePanels>
        <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
      </template>
    </StatePanels>
  </section>
</template>
