<template>

  <div class="h-dvh flex flex-col md:flex-row bg-slate-950 text-slate-100">

    <aside class="w-60 shrink-0 border-r border-slate-800 p-4 flex flex-col items-center gap-3 max-md:w-full max-md:flex-row max-md:border-b max-md:border-r-0 max-md:p-2.5 max-md:gap-2.5">

      <img :src="heroUrl" class="w-full rounded-lg max-md:w-11 max-md:h-11 max-md:rounded-full max-md:object-cover max-md:object-top max-md:shrink-0" alt="苏晚晴" />

      <div class="text-lg font-bold mt-1 max-md:mt-0 max-md:text-base max-md:shrink-0">苏晚晴</div>

      <div class="w-full max-md:flex-1 max-md:min-w-0">

        <div class="text-xs text-slate-400 flex justify-between"><span class="max-md:hidden">好感度</span><span>{{ affinity.toFixed(2) }}<span class="md:hidden"> · {{ quota }}轮</span></span></div>

        <div class="w-full h-2 bg-slate-800 rounded-full overflow-hidden max-md:h-1.5 max-md:mt-1">

          <div class="h-full bg-rose-500 rounded-full transition-all" :style="{ width: (affinity * 100).toFixed(1) + '%' }"></div>

        </div>

        <div class="text-xs text-slate-500 mt-1 max-md:hidden">今日剩余配额 {{ quota }} 轮</div>

      </div>

    </aside>

    <main class="flex-1 flex flex-col min-w-0 relative overflow-hidden">

      <div class="absolute inset-0 bg-cover bg-center transition-all duration-1000" :style="{ backgroundImage: 'url(' + bgUrl + ')' }"></div>

      <div class="absolute inset-0 bg-gradient-to-b from-slate-950/70 via-slate-950/30 to-slate-950/85"></div>

      <header class="p-3 border-b border-slate-800/60 text-sm flex-none relative z-10">

        <span v-if="chapterTitle" class="text-emerald-400">第{{ chapterIdx }}章【{{ chapterTitle }}】</span>

        <span class="text-slate-400 ml-2">· {{ mode || "—" }}</span>

      </header>

      <div ref="chatEl" class="flex-1 overflow-y-auto p-4 space-y-3 relative z-10">

        <div v-for="(m, i) in msgs" :key="i" :class="m.role === 'user' ? 'text-right' : 'text-left'">

          <div v-if="m.role === 'ai' && m.narration" class="italic text-slate-200 text-center py-3 px-8 leading-7 drop-shadow">{{ m.text }}<span v-if="m.cursor">▍</span></div>

          <span v-else :class="[m.role === 'user' ? 'bg-sky-700/90' : 'bg-slate-800/85', 'inline-block rounded-lg px-3 py-2 max-w-[75%] text-left whitespace-pre-wrap leading-7 backdrop-blur-sm']">{{ m.text }}<span v-if="m.cursor">▍</span></span>

        </div>

      </div>

      <div v-if="choices.length && !streaming" class="px-4 pb-2 flex flex-wrap gap-2 flex-none relative z-10">

        <button v-for="(c, i) in choices" :key="i" @click="send(c.text)" class="border border-emerald-500 text-emerald-300 bg-slate-900/70 px-3 py-1.5 rounded-lg text-sm hover:bg-emerald-600 hover:text-white transition">{{ c.text }}</button>

      </div>

      <div class="p-4 border-t border-slate-800/60 flex gap-2 flex-none relative z-10">

        <input v-model="draft" @keydown.enter="send()" :disabled="streaming" class="flex-1 bg-slate-900/80 rounded-lg px-3 py-2 text-sm outline-none disabled:opacity-50 backdrop-blur-sm" placeholder="输入消息，回车发送…" />

        <button @click="send()" :disabled="streaming || !draft.trim()" class="bg-emerald-600 px-5 rounded-lg text-sm font-bold disabled:opacity-50">发送</button>

      </div>

    </main>

  </div>

</template>



<script setup>

import { ref, computed, onMounted, nextTick } from 'vue'

import cityBg from './assets/scenes/city.jpg'

import mountainBg from './assets/scenes/mountain.jpg'

import campfireBg from './assets/scenes/campfire.jpg'

import forestBg from './assets/scenes/forest.jpg'

import sunriseBg from './assets/scenes/sunrise.jpg'



const BG = { city: cityBg, mountain: mountainBg, campfire: campfireBg, forest: forestBg, sunrise: sunriseBg }

const heroUrl = '/heroes/su_city.png'

const affinity = ref(0.15), quota = ref(10), chapterIdx = ref(1), chapterTitle = ref(''), mode = ref('')

const scene = ref('city')

const bgUrl = computed(() => BG[scene.value] || BG.city)

const msgs = ref([]), choices = ref([]), draft = ref(''), streaming = ref(false)

const token = ref(''), convId = ref(null), chatEl = ref(null)



const CH_TITLES = { 1: '出发前夜', 2: '山中首日', 3: '营地夜话' }



onMounted(async () => {

  let did = localStorage.getItem('device_id')

  if (!did) { did = 'vue-' + Math.random().toString(36).slice(2, 10); localStorage.setItem('device_id', did) }

  const login = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ device_id: did }) }).then(r => r.json())

  token.value = login.token

  const H = { Authorization: 'Bearer ' + token.value, 'Content-Type': 'application/json' }

  const saved = localStorage.getItem('conv_id')

  let restored = false

  if (saved) {

    try {

      const r = await fetch('/api/conversations/' + saved + '/messages', { headers: H }).then(x => x.json())

      const list = Array.isArray(r) ? r : (r.messages || r.items || [])

      if (list.length) {

        msgs.value = list.map(m => ({ role: m.role === 'user' ? 'user' : 'ai', text: m.text || m.content || '', narration: !!(m.narration || m.mode === 'narration') }))

        convId.value = Number(saved)

        const turns = (r.total_turns != null) ? r.total_turns : msgs.value.filter(m => m.role === 'ai').length

        chapterIdx.value = Math.floor(turns / 3) + 1

        chapterTitle.value = CH_TITLES[chapterIdx.value] || ''

        if (r.affinity != null) affinity.value = r.affinity

        restored = true

      }

    } catch (e) { localStorage.removeItem('conv_id') }

  }

  if (!restored) {

    const conv = await fetch('/api/conversations', { method: 'POST', headers: H, body: JSON.stringify({ character_id: 1 }) }).then(x => x.json())

    convId.value = conv.id

    localStorage.setItem('conv_id', String(conv.id))

    msgs.value.push({ role: 'ai', text: conv.greeting, narration: false })

  }

  try { const q = await fetch('/api/quota/me', { headers: H }).then(x => x.json()); if (q.quota_left != null) quota.value = q.quota_left } catch (e) {}

})



async function send(text) {

  const content = (text || draft.value).trim()

  if (!content || streaming.value) return

  draft.value = ''; choices.value = []; streaming.value = true

  msgs.value.push({ role: 'user', text: content })

  const bubble = { role: 'ai', text: '', cursor: true, narration: false }

  msgs.value.push(bubble)

  await scroll()

  try {

    const resp = await fetch('/api/conversations/' + convId.value + '/messages/stream', {

      method: 'POST',

      headers: { Authorization: 'Bearer ' + token.value, 'Content-Type': 'application/json' },

      body: JSON.stringify({ content: content })

    })

    const reader = resp.body.getReader(), dec = new TextDecoder('utf-8')

    let buf = ''

    while (true) {

      const { done, value } = await reader.read()

      if (done) break

      buf += dec.decode(value, { stream: true })

      let idx

      while ((idx = buf.indexOf('\n\n')) >= 0) {

        const block = buf.slice(0, idx); buf = buf.slice(idx + 2)

        let ev = 'message', ds = ''

        block.split('\n').forEach(l => { if (l.startsWith('event:')) ev = l.slice(6).trim(); else if (l.startsWith('data:')) ds += l.slice(5).trim() })

        if (!ds) continue

        const d = JSON.parse(ds)

        if (ev === 'meta') {

          chapterIdx.value = d.chapter_idx; chapterTitle.value = d.chapter_title; mode.value = d.mode

          bubble.narration = d.mode === 'narration'

          choices.value = d.choices || []

        } else if (ev === 'delta') { bubble.text += d.t; await scroll() }

        else if (ev === 'replace') bubble.text = d.t

        else if (ev === 'done') {


          affinity.value = d.affinity; quota.value = d.quota_left

          scene.value = d.scene || scene.value

        } else if (ev === 'error') bubble.text = '⚠️ ' + d.detail

      }

    }

  } catch (e) { bubble.text = '⚠️ 网络错误: ' + e }

  bubble.cursor = false; streaming.value = false

}



async function scroll() { await nextTick(); if (chatEl.value) chatEl.value.scrollTop = chatEl.value.scrollHeight }

</script>

