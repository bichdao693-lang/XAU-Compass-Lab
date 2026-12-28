<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime, formatNumber, formatPercent, labelOf, STATUS_LABEL } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'

const state = ref('loading')
const error = ref('')
const health = ref(null)
const sentiment = ref(null)
const account = ref(null)
const riskStatus = ref(null)
const news = ref([])
const signals = ref([])

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const [h, s, a, r, n, sig] = await Promise.all([
      api.health().catch(() => null),
      api.sentiment('4h').catch(() => null),
      api.paperAccount().catch(() => null),
      api.riskStatus().catch(() => null),
      api.news({ page: 1, page_size: 5 }).catch(() => null),
      api.signals({ page: 1, page_size: 5 }).catch(() => null)
    ])
    health.value = h
    sentiment.value = s
    account.value = a
    riskStatus.value = r
    news.value = n?.items || []
    signals.value = sig?.items || []
    state.value = 'populated'
  } catch (err) {
    error.value = err.message
    state.value = 'error'
  }
}

onMounted(load)
</script>

<template>
  <StatePanels :state="state" :error="error" @action="load">
    <div class="callout" v-if="health && (!health.db_connected || !health.redis_connected)">
      服务已连接，但数据库或缓存尚未就绪。请检查 PostgreSQL / Redis 与环境变量配置。
    </div>

    <section class="grid grid--metrics" aria-label="关键指标">
      <article class="card card--hover">
        <p class="metric__label">系统状态</p>
        <p class="metric__value">{{ health?.status === 'ok' || health?.status === 'healthy' ? '正常' : health?.status || '未知' }}</p>
        <p class="metric__note">数据库 {{ health?.db_connected ? '已连接' : '未连接' }} · 缓存 {{ health?.redis_connected ? '已连接' : '未连接' }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">4h 平均情绪分</p>
        <p class="metric__value">{{ formatNumber(sentiment?.avg_score, 3) }}</p>
        <p class="metric__note">正面 {{ sentiment?.positive_count ?? 0 }} · 中性 {{ sentiment?.neutral_count ?? 0 }} · 负面 {{ sentiment?.negative_count ?? 0 }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">模拟账户总权益</p>
        <p class="metric__value">{{ formatNumber(account?.total_equity, 2) }}</p>
        <p class="metric__note">持仓 {{ account?.open_positions ?? 0 }} 笔 · 今日盈亏 {{ formatNumber(account?.today_pnl, 2) }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">风控状态</p>
        <p class="metric__value">{{ riskStatus?.circuit_breaker_active ? '熔断中' : (riskStatus?.trading_enabled ? '运行中' : '已暂停') }}</p>
        <p class="metric__note">当前回撤 {{ formatPercent(riskStatus?.current_drawdown) }} / 上限 {{ formatPercent(riskStatus?.max_drawdown_limit) }}</p>
      </article>
    </section>

    <section class="grid grid--two">
      <article class="card">
        <div class="card__header">
          <div>
            <h3 class="card__title">最新新闻</h3>
            <p class="card__subtitle">进入研究流程的黄金相关资讯</p>
          </div>
          <router-link class="button button--ghost button--sm" to="/news">查看全部</router-link>
        </div>
        <StatePanels :state="news.length ? 'populated' : 'empty'" title="还没有采集到新闻" description="启动后台采集任务并配置新闻源后，这里会显示最新条目。">
          <div class="list">
            <div v-for="item in news" :key="item.id" class="list-item">
              <h4 class="list-item__title">{{ item.title }}</h4>
              <div class="list-item__meta">
                <span>{{ item.source_name || item.source_id || '未知来源' }}</span>
                <span>{{ formatDateTime(item.published_at) }}</span>
                <span class="chip" :class="item.sentiment?.label === 'negative' ? 'chip--negative' : 'chip--neutral'">{{ item.sentiment?.label || '未分析' }}</span>
              </div>
            </div>
          </div>
        </StatePanels>
      </article>

      <article class="card">
        <div class="card__header">
          <div>
            <h3 class="card__title">最新策略信号</h3>
            <p class="card__subtitle">由规则、模型或组合策略生成</p>
          </div>
          <router-link class="button button--ghost button--sm" to="/signals">查看全部</router-link>
        </div>
        <StatePanels :state="signals.length ? 'populated' : 'empty'" title="还没有生成信号" description="运行策略任务后，这里会展示买入、卖出或观望信号及其依据。">
          <div class="list">
            <div v-for="item in signals" :key="item.id" class="list-item">
              <div class="list-item__meta">
                <span class="chip" :class="item.direction === 'SELL' ? 'chip--negative' : 'chip--gold'">{{ item.direction }}</span>
                <span>{{ item.strategy_name }}</span>
                <span>{{ formatDateTime(item.signal_time) }}</span>
                <span>强度 {{ formatNumber(item.strength, 3) }}</span>
              </div>
              <p class="list-item__body">{{ item.reasoning }}</p>
            </div>
          </div>
        </StatePanels>
      </article>
    </section>

    <div class="callout callout--warning">
      研究边界：新闻情感分类准确率不等于金价涨跌预测准确率；模拟交易结果不能证明长期盈利。本平台不提供真实资金交易。
    </div>
  </StatePanels>
</template>
