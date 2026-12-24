import test from 'node:test';
import assert from 'node:assert/strict';
import { fluxos } from '../fluxos/fluxos.js';

for (const [nome, f] of Object.entries(fluxos)) {
  test(`${nome}: toda alternativa leva a uma etapa que existe`, () => {
    for (const [id, etapa] of Object.entries(f.N)) for (const [texto, destino] of etapa.o ?? []) assert.ok(f.N[destino], `${id} › ${texto}`);
  });
  test(`${nome}: toda etapa é alcançada e todo caminho chega a um desfecho`, () => {
    const visitadas = new Set(), fila = f.as.map(a => a[1]);
    while (fila.length) { const id = fila.pop(); if (visitadas.has(id)) continue; visitadas.add(id); for (const o of f.N[id].o ?? []) fila.push(o[1]); }
    assert.deepEqual(Object.keys(f.N).filter(id => !visitadas.has(id)), []);
    const chega = new Set(Object.keys(f.N).filter(id => f.N[id].st?.[0] === 'ok'));
    for (let mudou = true; mudou;) { mudou = false; for (const [id, e] of Object.entries(f.N)) if (!chega.has(id) && (e.o ?? []).some(o => chega.has(o[1]))) { chega.add(id); mudou = true; } }
    assert.deepEqual(Object.keys(f.N).filter(id => !chega.has(id)), []);
  });
  test(`${nome}: toda etapa tem responsável e aparece no mapa`, () => {
    const noMapa = new Set(f.G.n.map(n => n[0]));
    for (const [id, e] of Object.entries(f.N)) { assert.ok(e.r, id); assert.ok(noMapa.has(id), id); }
  });
}
