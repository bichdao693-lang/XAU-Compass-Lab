<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime, formatNumber, formatPercent, labelOf, STATUS_LABEL } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const state = ref('loading')
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const status = ref('')
const detail = ref(null)
const detailLoading = ref(false)

const form = ref({
  strategy_run_id: '',
  start_date: '',
  end_date: '',
  initial_capital: 10000,
  slippage_bps: 0,
  commission_bps: 0
})
const creating = ref(false)
const formMessage = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const data = await api.backtests({ page: page.value, page_size: pageSize, status: status.value })
    items.value = data.items || []
    total.value = data.total || 0
    state.value = 'populated'
  } catch (err) {
    error.value = err.message
    state.value = 'error'
  }
}

function setPage(p) {
  page.value = p
  load()
}

async function openDetail(id) {
  detailLoading.value = true
  try {
    detail.value = await api.backtestDetail(id)
  } catch (err) {
    formMessage.value = err.message
  } finally {
    detailLoading.value = false
  }
}

async function createBacktest() {
  formMessage.value = ''
  if (!form.value.strategy_run_id.trim() || !form.value.start_date || !form.value.end_date) {
    formMessage.value = '请填写策略运行 ID、开始日期和结束日期'
    return
  }
  creating.value = true
  try {
    const res = await api.createBacktest({
      strategy_run_id: form.value.strategy_run_id.trim(),
      start_date: form.value.start_date,
      end_date: form.value.end_date,
      initial_capital: Number(form.value.initial_capital),
      slippage_bps: Number(form.value.slippage_bps),
      commission_bps: Number(form.value.commission_bps)
    })
    formMessage.value = `已创建回测任务：${res.backtest_id}（${res.status}）`
    await load()
  } catch (err) {
    formMessage.value = err.message
  } finally {
    creating.value = false
  }
}

onMounted(load)
</script>

<template>
  <section class="card">
    <div class="card__header">
      <div>
        <h3 class="card__title">新建回测</h3>
        <p class="card__subtitle">按逐根 K 线模拟，考虑手续费与滑点；需要 trader 或 admin 权限</p>
      </div>
    </div>
    <form class="toolbar" @submit.prevent="createBacktest">
      <div class="field field--grow">
        <label class="field__label" for="bt-strategy">策略运行 ID <span class="req">*</span></label>
        <input id="bt-strategy" v-model="form.strategy_run_id" class="input" type="text" placeholder="UUID" />
      </div>
      <div class="field">
        <label class="field__label" for="bt-start">开始日期 <span class="req">*</span></label>
        <input id="bt-start" v-model="form.start_date" class="input" type="date" />
      </div>
      <div class="field">
        <label class="field__label" for="bt-end">结束日期 <span class="req">*</span></label>
        <input id="bt-end" v-model="form.end_date" class="input" type="date" />
      </div>
      <div class="field">
        <label class="field__label" for="bt-capital">初始资金</label>
        <input id="bt-capital" v-model.number="form.initial_capital" class="input" type="number" min="1" />
      </div>
      <div class="field">
        <label class="field__label" for="bt-slippage">滑点 bps</label>
        <input id="bt-slippage" v-model.number="form.slippage_bps" class="input" type="number" min="0" />
      </div>
      <div class="field">
        <label class="field__label" for="bt-commission">手续费 bps</label>
        <input id="bt-commission" v-model.number="form.commission_bps" class="input" type="number" min="0" />
      </div>
      <button class="button button--primary" type="submit" :disabled="creating">{{ creating ? '提交中...' : '创建回测' }}</button>
    </form>
    <p v-if="formMessage" class="field__error" style="margin-top:12px" role="status">{{ formMessage }}</p>
  </section>

  <section class="card">
    <div class="card__header">
      <div>
        <h3 class="card__title">回测记录</h3>
        <p class="card__subtitle">点击「查看详情」查看权益曲线与成交明细</p>
      </div>
      <select v-model="status" class="input" style="max-width:180px" @change="page = 1; load()">
        <option value="">全部状态</option>
        <option value="pending">等待中</option>
        <option value="running">进行中</option>
        <option value="completed">已完成</option>
        <option value="failed">失败</option>
      </select>
    </div>

    <StatePanels :state="state" :error="error" @action="load">
      <template #default>
        <StatePanels :state="items.length ? 'populated' : 'empty'" title="还没有回测记录" description="填写上方表单创建一次回测，或等待研究任务生成结果。">
          <div class="table-wrap">
            <table class="table">
              <thead>
                <tr>
                  <th>创建时间</th>
                  <th>策略</th>
                  <th>区间</th>
                  <th>状态</th>
                  <th>总收益</th>
                  <th>最大回撤</th>
                  <th>夏普</th>
                  <th>交易数</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in items" :key="item.id">
                  <td>{{ formatDateTime(item.created_at) }}</td>
                  <td>{{ item.strategy_name }}</td>
                  <td>{{ item.start_date }} ~ {{ item.end_date }}</td>
                  <td><span class="chip chip--neutral">{{ labelOf(STATUS_LABEL, item.status) }}</span></td>
                  <td>{{ formatPercent(item.total_return) }}</td>
                  <td>{{ formatPercent(item.max_drawdown) }}</td>
                  <td>{{ formatNumber(item.sharpe_ratio, 3) }}</td>
                  <td>{{ item.total_trades }}</td>
                  <td><button class="button button--secondary button--sm" type="button" @click="openDetail(item.id)">查看详情</button></td>
                </tr>
              </tbody>
            </table>
          </div>
        </StatePanels>
        <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
      </template>
    </StatePanels>
  </section>

  <section v-if="detail || detailLoading" class="card">
    <div class="card__header">
      <div>
        <h3 class="card__title">回测详情</h3>
        <p class="card__subtitle">{{ detail?.strategy_name }} · {{ detail?.start_date }} ~ {{ detail?.end_date }}</p>
      </div>
      <button class="button button--ghost button--sm" type="button" @click="detail = null">关闭</button>
    </div>
    <div v-if="detailLoading" class="skeleton skeleton--block"></div>
    <div v-else class="grid">
      <div class="callout" v-if="detail?.error_message">回测失败原因：{{ detail.error_message }}</div>
      <div class="grid grid--metrics">
        <div class="card"><p class="metric__label">期末资金</p><p class="metric__value">{{ formatNumber(detail?.final_capital, 2) }}</p></div>
        <div class="card"><p class="metric__label">总收益</p><p class="metric__value">{{ formatPercent(detail?.total_return) }}</p></div>
        <div class="card"><p class="metric__label">胜率</p><p class="metric__value">{{ formatPercent(detail?.win_rate, 1) }}</p></div>
      </div>
      <div v-if="detail?.trade_log?.length" class="table-wrap">
        <table class="table">
          <thead><tr><th>方向</th><th>开仓</th><th>平仓</th><th>平仓原因</th><th>净盈亏</th></tr></thead>
          <tbody>
            <tr v-for="(t, i) in detail.trade_log" :key="i">
              <td>{{ t.side }}</td>
              <td>{{ formatDateTime(t.entry_time) }} @ {{ formatNumber(t.entry_price, 4) }}</td>
              <td>{{ formatDateTime(t.exit_time) }} @ {{ formatNumber(t.exit_price, 4) }}</td>
              <td>{{ t.exit_reason }}</td>
              <td>{{ formatNumber(t.net_pnl, 2) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>
