<script setup>
import { inject, onMounted, ref } from 'vue'
import { api } from '../lib/api'
import { formatDateTime } from '../lib/format'
import { useAuthStore } from '../stores/auth'
import StatePanels from '../components/StatePanels.vue'
import PaginationBar from '../components/PaginationBar.vue'

const auth = useAuthStore()
const notify = inject('notify')

const state = ref('loading')
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const q = ref('')

const form = ref({ title: '', content: '' })
const editingId = ref('')
const submitting = ref(false)
const formError = ref('')

async function load() {
  state.value = 'loading'
  error.value = ''
  try {
    const data = await api.notes({ page: page.value, page_size: pageSize, q: q.value })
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

function startEdit(item) {
  editingId.value = item.id
  form.value = { title: item.title, content: item.content }
  formError.value = ''
}

function resetForm() {
  editingId.value = ''
  form.value = { title: '', content: '' }
  formError.value = ''
}

function focusCreateForm() {
  const titleInput = document.getElementById('note-title')
  if (!titleInput) return
  titleInput.scrollIntoView({ behavior: 'smooth', block: 'center' })
  titleInput.focus()
}

async function submit() {
  formError.value = ''
  if (!form.value.title.trim() || !form.value.content.trim()) {
    formError.value = '请填写标题和内容'
    return
  }
  submitting.value = true
  try {
    if (editingId.value) {
      await api.updateNote(editingId.value, form.value)
      notify('备注已更新')
    } else {
      await api.createNote(form.value)
      notify('备注已创建')
    }
    resetForm()
    await load()
  } catch (err) {
    formError.value = err.message
  } finally {
    submitting.value = false
  }
}

async function remove(item) {
  if (!window.confirm(`确定删除「${item.title}」吗？`)) return
  try {
    await api.deleteNote(item.id)
    notify('备注已删除')
    await load()
  } catch (err) {
    notify(err.message, true)
  }
}

onMounted(load)
</script>

<template>
  <section class="card" v-if="auth.canTrade">
    <div class="card__header">
      <div>
        <h3 class="card__title">{{ editingId ? '编辑研究备注' : '新增研究备注' }}</h3>
        <p class="card__subtitle">记录策略观察、回测结论与复盘思路（trader / admin 可写）</p>
      </div>
      <button v-if="editingId" class="button button--ghost button--sm" type="button" @click="resetForm">取消编辑</button>
    </div>
    <form class="grid" @submit.prevent="submit">
      <div class="field">
        <label class="field__label" for="note-title">标题 <span class="req">*</span></label>
        <input id="note-title" v-model="form.title" class="input" type="text" placeholder="例如：4月非农数据后的黄金情绪变化" />
      </div>
      <div class="field">
        <label class="field__label" for="note-content">内容 <span class="req">*</span></label>
        <textarea id="note-content" v-model="form.content" class="textarea" placeholder="记录你的分析过程与依据"></textarea>
      </div>
      <p v-if="formError" class="field__error" role="alert">{{ formError }}</p>
      <div class="button-row">
        <button class="button button--primary" type="submit" :disabled="submitting">{{ submitting ? '保存中...' : (editingId ? '保存修改' : '创建备注') }}</button>
      </div>
    </form>
  </section>

  <section class="card">
    <div class="card__header">
      <div>
        <h3 class="card__title">备注列表</h3>
        <p class="card__subtitle">支持关键词搜索、分页与作者权限控制</p>
      </div>
    </div>
    <form class="toolbar" @submit.prevent="search">
      <div class="field field--grow">
        <label class="field__label" for="note-q">关键词（标题 / 内容）</label>
        <input id="note-q" v-model="q" class="input" type="search" placeholder="搜索备注" />
      </div>
      <button class="button button--primary" type="submit">搜索</button>
      <button class="button button--ghost" type="button" @click="q = ''; search()">重置</button>
    </form>
  </section>

  <section class="card">
    <StatePanels :state="state" :error="error" @action="load">
      <template #default>
        <StatePanels :state="items.length ? 'populated' : 'empty'" title="还没有研究备注" description="记录第一条策略观察，让研究过程可追溯、可复盘。" :action-label="auth.canTrade ? '去上方创建' : ''" @action="focusCreateForm">
          <div class="list">
            <article v-for="item in items" :key="item.id" class="list-item">
              <h4 class="list-item__title">{{ item.title }}</h4>
              <p class="list-item__body" style="white-space:pre-wrap">{{ item.content }}</p>
              <div class="list-item__meta">
                <span>更新于 {{ formatDateTime(item.updated_at) }}</span>
                <span class="chip chip--neutral">{{ item.created_by.slice(0, 8) }}</span>
              </div>
              <div v-if="auth.canTrade && (auth.isAdmin || item.created_by === auth.user?.id)" class="button-row">
                <button class="button button--secondary button--sm" type="button" @click="startEdit(item)">编辑</button>
                <button class="button button--danger button--sm" type="button" @click="remove(item)">删除</button>
              </div>
            </article>
          </div>
        </StatePanels>
        <PaginationBar :page="page" :page-size="pageSize" :total="total" @update:page="setPage" />
      </template>
    </StatePanels>
  </section>
</template>
