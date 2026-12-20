import {PGlite} from '@electric-sql/pglite'
import fs from 'node:fs'
const db=new PGlite()
await db.exec(`create role anon;create role authenticated;create schema auth;create table auth.users(id uuid primary key);
insert into auth.users values('00000000-0000-0000-0000-000000000001');
create function auth.uid() returns uuid language sql as $$select '00000000-0000-0000-0000-000000000001'::uuid$$;`)
await db.exec(fs.readFileSync(new URL('../banco/caju.sql',import.meta.url),'utf8'))
console.log(await db.query(`select reservar(gen_random_uuid(),'[{"id":"dunas-0-0-0","valor":420,"q":2}]')`))
console.log(await db.query("select simular(id,'Pago') from pedidos"))
console.log(await db.query("select total,codigos from pedidos"))
import assert from 'node:assert/strict'
await db.exec("set role authenticated")
const [{id,total,codigos}]=(await db.query("select * from public.pedidos")).rows
assert.equal(total,'858.00')
assert.equal(codigos.length,2)
await assert.rejects(db.exec('delete from public.pedidos'))
await db.query("select simular(id,'Pago') from pedidos")
assert.deepEqual((await db.query('select codigos from pedidos')).rows[0].codigos,codigos)
await assert.rejects(db.exec(`select reservar(gen_random_uuid(),'[{"id":"dunas-0-0-0","valor":1,"q":1}]')`),/Preço/)
await assert.rejects(db.exec(`select reservar(gen_random_uuid(),'[{"id":"dunas-0-0-0","valor":420,"q":99}]')`),/vagas/)
await db.exec(`reset role;create or replace function auth.uid() returns uuid language sql as $$select '00000000-0000-0000-0000-000000000002'::uuid$$;set role authenticated`)
assert.equal((await db.query('select * from pedidos')).rows.length,0)
console.log("Postgres OK")
