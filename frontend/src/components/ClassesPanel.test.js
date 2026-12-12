import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import { api, ApiError } from '../lib/api.js'
import ClassesPanel from './ClassesPanel.vue'

vi.mock('../lib/api.js', async (importOriginal) => ({
  ...(await importOriginal()),
  api: { classes: vi.fn(), createClass: vi.fn(), updateClass: vi.fn(), deleteClass: vi.fn() },
}))

const MINE = { id: 1, code: 'my-class', name: 'My class', grade: null, year: 2026, deletes_on: '2027-01-01' }
const EAST = { id: 2, code: 'grade-2-east', name: 'Grade 2 East', grade: 2, year: 2026, deletes_on: '2027-01-01' }
const panel = (classes = [MINE]) => mount(ClassesPanel, { props: { classes } })
const button = (w, text) => w.findAll('button').find((b) => b.text().startsWith(text))

beforeEach(() => {
  vi.resetAllMocks()
  api.classes.mockResolvedValue([MINE, EAST])
})

describe('ClassesPanel', () => {
  it('makes a class with a grade, then shares the new list', async () => {
    const w = panel()
    await w.find('#new-class-name').setValue('  Grade 2 East ')
    await w.find('#new-class-grade').setValue('2')
    await w.find('form').trigger('submit')
    await flushPromises()
    expect(api.createClass).toHaveBeenCalledWith({ name: 'Grade 2 East', grade: 2 })
    expect(w.emitted('changed')[0][0]).toEqual([MINE, EAST])
    expect(w.find('#new-class-name').element.value).toBe('')
  })

  it('asks for a name rather than sending an empty one', async () => {
    const w = panel()
    await w.find('form').trigger('submit')
    expect(api.createClass).not.toHaveBeenCalled()
    expect(w.find('[role=alert]').text()).toContain('Give the class a name')
  })

  it("renames a class and keeps its school year, so its end-of-year deletion doesn't change", async () => {
    const w = panel()
    expect(button(w, 'Save').attributes('disabled')).toBeDefined() // nothing changed yet
    await w.find('#class-name-1').setValue('Grade 1')
    await w.find('#class-grade-1').setValue('1')
    await button(w, 'Save').trigger('click')
    await flushPromises()
    expect(api.updateClass).toHaveBeenCalledWith(1, { name: 'Grade 1', grade: 1, year: 2026 })
  })

  it('says why a class could not be deleted', async () => {
    api.deleteClass.mockRejectedValue(new ApiError(409, 'This class still has learners.'))
    const w = panel([MINE, EAST])
    await button(w, 'Delete').trigger('click')
    await flushPromises()
    expect(api.deleteClass).toHaveBeenCalledWith(1)
    expect(w.find('[role=alert]').text()).toBe('This class still has learners.')
    expect(w.emitted('changed')).toBeUndefined()
  })

  it('never offers to delete the only class', () => {
    expect(button(panel(), 'Delete')).toBeUndefined()
  })
})
