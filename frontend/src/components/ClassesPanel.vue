<script setup>
// The hub's classes: make one, rename it or set its grade, delete an empty one.
// Every hub starts with one class, "My class". With two or more, each device chooses
// which class's cards it shows, and new cards go into that class.
import { ref, watch } from 'vue'
import { api } from '../lib/api.js'
import { t } from '../lib/i18n.js'

const props = defineProps({ classes: { type: Array, required: true } })
const emit = defineEmits(['changed'])

const GRADES = [null, 1, 2, 3]
const drafts = ref({}) // class id -> { name, grade } being edited
const newName = ref('')
const newGrade = ref(null)
const error = ref('')
const busy = ref(false)

watch(
  () => props.classes,
  (list) => (drafts.value = Object.fromEntries(list.map((c) => [c.id, { name: c.name, grade: c.grade }]))),
  { immediate: true },
)

const changed = (c) => drafts.value[c.id] && (drafts.value[c.id].name.trim() !== c.name || drafts.value[c.id].grade !== c.grade)

async function run(work) {
  error.value = ''
  busy.value = true
  try {
    await work()
    emit('changed', await api.classes())
  } catch (e) {
    error.value = e.status === 422 ? t('classes.needsName') : e.message
  } finally {
    busy.value = false
  }
}

function add() {
  const name = newName.value.trim()
  if (!name) return (error.value = t('classes.needsName'))
  run(async () => {
    await api.createClass({ name, grade: newGrade.value })
    newName.value = ''
    newGrade.value = null
  })
}

// The year goes back unchanged: leaving it out would mean "never delete its learners".
const save = (c) =>
  run(() => api.updateClass(c.id, { name: drafts.value[c.id].name.trim(), grade: drafts.value[c.id].grade, year: c.year }))

const remove = (c) => run(() => api.deleteClass(c.id))
</script>

<template>
  <section class="classes">
    <h2>{{ t('classes.title') }}</h2>
    <p class="note">{{ t('classes.note') }}</p>
    <p v-if="error" role="alert" class="error">{{ error }}</p>

    <ul class="list">
      <li v-for="c in classes" :key="c.id">
        <label class="visually-hidden" :for="`class-name-${c.id}`">{{ t('classes.name') }}</label>
        <input :id="`class-name-${c.id}`" v-model="drafts[c.id].name" maxlength="40" autocomplete="off" />
        <label class="visually-hidden" :for="`class-grade-${c.id}`">{{ t('classes.grade') }}</label>
        <select :id="`class-grade-${c.id}`" v-model="drafts[c.id].grade">
          <option v-for="g in GRADES" :key="String(g)" :value="g">
            {{ g ? t('app.grade', { grade: g }) : t('classes.mixed') }}
          </option>
        </select>
        <button type="button" :disabled="busy || !changed(c) || !drafts[c.id].name.trim()" @click="save(c)">
          {{ t('classes.save') }}<span class="visually-hidden"> {{ c.name }}</span>
        </button>
        <button v-if="classes.length > 1" type="button" :disabled="busy" @click="remove(c)">
          {{ t('classes.delete') }}<span class="visually-hidden"> {{ c.name }}</span>
        </button>
      </li>
    </ul>

    <form class="add" @submit.prevent="add">
      <label for="new-class-name">{{ t('classes.name') }}</label>
      <input id="new-class-name" v-model="newName" maxlength="40" autocomplete="off" :placeholder="t('classes.example')" />
      <label for="new-class-grade">{{ t('classes.grade') }}</label>
      <select id="new-class-grade" v-model="newGrade">
        <option v-for="g in GRADES" :key="String(g)" :value="g">
          {{ g ? t('app.grade', { grade: g }) : t('classes.mixed') }}
        </option>
      </select>
      <button type="submit" class="primary" :disabled="busy">{{ t('classes.add') }}</button>
    </form>
  </section>
</template>

<style scoped>
.classes {
  display: grid;
  gap: 10px;
}

.list {
  display: grid;
  gap: 6px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.list li,
.add {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}

.list input,
.add input {
  flex: 1 1 10rem;
}

.error {
  margin: 0;
  color: var(--try);
  font-weight: 600;
}
</style>
