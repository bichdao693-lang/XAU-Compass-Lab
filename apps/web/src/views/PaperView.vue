<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime, formatNumber } from '../lib/format'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const state = ref('loading')
const error = ref('')
const account = ref(null)
const orders = ref([])
const positions = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const status = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const [a, o, p] = await Promise.all([
      api.paperAccount(),
      api.paperOrders({ page: page.value, page_size: pageSize, status: status.value }),
      api.paperPositions({ page: 1, page_size: 100 })
    ])
    account.value = a
    orders.value = o.items || []
    total.value = o.total || 0
    positions.value = p.items || []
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

onMounted(load)
</script>

<template>
  <StatePanels :state="state" :error="error" @action="load">
    <section class="grid grid--metrics">
      <article class="card card--hover">
        <p class="metric__label">总权益</p>
        <p class="metric__value">{{ formatNumber(account?.total_equity, 2) }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">可用现金</p>
        <p class="metric__value">{{ formatNumber(account?.cash, 2) }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">浮动盈亏</p>
        <p class="metric__value">{{ formatNumber(account?.unrealized_pnl, 2) }}</p>
      </article>
      <article class="card card--hover">
        <p class="metric__label">已实现盈亏</p>
        <p class="metric__value">{{ formatNumber(account?.realized_pnl, 2) }}</p>
      </article>
    </section>

    <section class="card">
      <div class="card__header">
        <div>
          <h3 class="card__title">当前持仓</h3>
          <p class="card__subtitle">虚拟资金持仓，支持止损、止盈与移动止损</p>
        </div>
      </div>
      <StatePanels :state="positions.length ? 'populated' : 'empty'" title="当前没有持仓" description="当策略信号通过风控后，系统会在模拟账户中生成持仓记录。">
        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr><th>品种</th><th>方向</th><th>数量</th><th>开仓价</th><th>现价</th><th>浮动盈亏</th><th>止损 / 止盈</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in positions" :key="item.id">
                <td>{{ item.symbol }}</td>
                <td><span class="chip" :class="item.side === 'SELL' ? 'chip--negative' : 'chip--gold'">{{ item.side }}</span></td>
                <td>{{ formatNumber(item.quantity, 4) }}</td>
                <td>{{ formatNumber(item.entry_price, 4) }}</td>
                <td>{{ formatNumber(item.current_price, 4) }}</td>
                <td>{{ formatNumber(item.unrealized_pnl, 2) }}</td>
                <td>{{ formatNumber(item.stop_loss, 4) }} / {{ formatNumber(item.take_profit, 4) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </StatePanels>
    </section>

    <section class="card">
      <div class="card__header">
        <div>
          <h3 class="card__title">模拟订单</h3>
          <p class="card__subtitle">包含成交与风控拒绝记录</p>
        </div>
        <select v-model="status" class="input" style="max-width:180px" @change="page = 1; load()">
          <option value="">全部状态</option>
          <option value="filled">已成交</option>
          <option value="rejected">已拒绝</option>
          <option value="pending">等待中</option>
        </select>
      </div>
      <StatePanels :state="orders.length ? 'populated' : 'empty'" title="还没有模拟订单" description="策略产生信号并通过风控检查后，订单会记录在这里。">
        <div class="table-wrap">
          <table class="table">
            <thead>
              <tr><th>创建时间</th><th>方向</th><th>数量</th><th>成交价</th><th>手续费</th><th>状态</th><th>备注</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in orders" :key="item.id">
                <td>{{ formatDateTime(item.created_at) }}</td>
                <td>{{ item.side }}</td>
                <td>{{ formatNumber(item.quantity, 4) }}</td>
                <td>{{ formatNumber(item.price, 4) }}</td>
                <td>{{ formatNumber(item.commission, 4) }}</td>
                <td><span class="chip chip--neutral">{{ item.status }}</span></td>
                <td>{{ item.reject_reason || '—' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </StatePanels>
      <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
    </section>

    <div class="callout callout--warning">模拟成交不等于真实成交质量，虚拟收益不能证明策略在真实市场中的盈利能力。</div>
  </StatePanels>
</template>
