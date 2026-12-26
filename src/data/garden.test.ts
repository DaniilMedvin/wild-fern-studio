import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { test } from 'node:test'
import { files, opacity, src, terraces } from './garden.ts'

test('на целом сезоне виден один кадр, между сезонами фон не просвечивает', () => {
  const at = (v: number) => files.map((_, i) => opacity(i, v))
  assert.deepEqual(at(0), [1, 0, 0, 0])
  assert.deepEqual(at(3), [0, 0, 0, 1])
  assert.deepEqual(at(1.25), [0, 1, 0.25, 0])
})

test('у каждой террасы есть все сезоны, подписи и кадры', () => {
  for (const t of terraces) {
    assert.equal(t.year.length, files.length, t.id)
    for (const view of ['side', 'top'] as const)
      for (let s = 0; s < 4; s++)
        for (const size of ['', '-s'])
          assert.ok(existsSync(`public/${src(t.id, view, s)}${size}.webp`), `${t.id} ${view} ${s}${size}`)
  }
})
