<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime, formatNumber, formatPercent } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const state = ref('loading')
const error = ref('')
const status = ref(null)
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const severity = ref('')
const eventType = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const [s, e] = await Promise.all([
      api.riskStatus(),
      api.riskEvents({ page: page.value, page_size: pageSize, severity: severity.value, event_type: eventType.value })
    ])
    status.value = s
    items.value = e.items || []
    total.value = e.total || 0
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
  <StatePanels :state="state" :error="error" @action="load">
    <section class="grid grid--metrics">
      <article class="card card--hover">
        <p class="metric__label">交易开关</p>
        <p class="metric__value">{{ status?.trading_enabled ? '启用' : '暂停' }}</p>
        <p class="metric__note">熔断状态：{{ status?.circuit_breaker_active ? '已触发' : '未触发' }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">当前回撤</p>
        <p class="metric__value">{{ formatPercent(status?.current_drawdown) }}</p>
        <p class="metric__note">上限 {{ formatPercent(status?.max_drawdown_limit) }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">持仓数量</p>
        <p class="metric__value">{{ status?.position_count ?? 0 }}</p>
        <p class="metric__note">上限 {{ status?.position_limit ?? 0 }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">最近风控事件</p>
        <p class="metric__value" style="font-size:20px">{{ status?.last_risk_event?.type || '无' }}</p>
        <p class="metric__note">{{ status?.last_risk_event ? formatDateTime(status.last_risk_event.time) : '暂无记录' }}</p>
      </article>
    </section>

    <section class="card">
      <div class="card__header">
        <div>
          <h3 class="card__title">风险事件筛选</h3>
          <p class="card__subtitle">按级别与类型查询风控触发记录</p>
        </div>
      </div>
      <form class="toolbar" @submit.prevent="search">
        <div class="field">
          <label class="field__label" for="risk-sev">级别</label>
          <select id="risk-sev" v-model="severity" class="input" @change="search">
            <option value="">全部</option>
            <option value="low">low</option>
            <option value="medium">medium</option>
            <option value="high">high</option>
            <option value="critical">critical</option>
          </select>
        </div>
        <div class="field field--grow">
          <label class="field__label" for="risk-type">事件类型</label>
          <input id="risk-type" v-model="eventType" class="input" type="text" placeholder="例如：circuit_breaker、max_drawdown" />
        </div>
        <button class="button button--primary" type="submit">搜索</button>
        <button class="button button--ghost" type="button" @click="severity = ''; eventType = ''; search()">重置</button>
      </form>
    </section>

    <section class="card">
      <StatePanels :state="items.length ? 'populated' : 'empty'" title="没有风险事件" description="当仓位、回撤或熔断规则被触发时，事件会记录在此，便于复盘。">
        <div class="list">
          <article v-for="item in items" :key="item.id" class="list-item">
            <div class="list-item__meta">
              <span class="chip" :class="severity === 'high' || severity === 'critical' ? 'chip--negative' : ''">{{ item.severity }}</span>
              <span>{{ item.event_type }}</span>
              <span>{{ formatDateTime(item.created_at) }}</span>
              <span>动作：{{ item.action_taken }}</span>
            </div>
            <p v-if="item.description" class="list-item__body">{{ item.description }}</p>
            <div class="list-item__meta">
              <span>触发值 {{ formatNumber(item.trigger_value, 4) }}</span>
              <span>阈值 {{ formatNumber(item.threshold_value, 4) }}</span>
            </div>
          </article>
        </div>
      </StatePanels>
      <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
    </section>
  </StatePanels>
</template>
