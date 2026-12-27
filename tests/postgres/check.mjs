import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import { PGlite } from '@electric-sql/pglite'
import { vector } from '@electric-sql/pglite-pgvector'

const db = new PGlite({ extensions: { vector } })
const migration = new URL('../../supabase/migrations/202612270001_drama_memory.sql', import.meta.url)
const alice = '00000000-0000-4000-8000-000000000001'
const bob = '00000000-0000-4000-8000-000000000002'
const query = async (sql, args=[]) => (await db.query(sql, args)).rows
const login = id => query("select set_config('request.jwt.claim.sub',$1,false)", [id])
const v = i => Array.from({length:384}, (_,n)=>Number(n===i))
const docs = [
  {kind:'guide', id:'g', version:'1', body:'wardrobe flat lay', encoder:'fixture',embedding:v(0)},
  {kind:'experience', id:'e', version:'1', body:'outfit drift', encoder:'fixture',embedding:v(1)},
  {kind:'lesson', id:'l', version:'1', body:'repair sleeve', encoder:'different',embedding:v(1)}
]
const index = (data,project='film') => query("select drama_reindex($1,'demo',$2)",[project,JSON.stringify(data)])
const search = (text,vec=null,model='demo') => query(
  "select * from drama_search('film',$1,$2,$3,'fixture',20)",
  [model,text,vec ? JSON.stringify(vec) : null])
try {
  // Only the Supabase identity function and roles are emulated.
  await db.exec(`
    create role anon;
    create role authenticated;
    create schema auth;
    create table auth.users(id uuid primary key);
    insert into auth.users values ('${alice}'), ('${bob}');
    create function auth.uid() returns uuid language sql stable as
      $$select nullif(current_setting('request.jwt.claim.sub',true),'')::uuid$$;
    grant usage on schema auth to authenticated;
  `)
  await db.exec(readFileSync(migration,'utf8'))
  await db.exec("set role anon")
  await assert.rejects(search("wardrobe"), /permission denied/)
  await db.exec("reset role; set role authenticated")
  await login(alice)
  await index(docs)
  await index([{...docs[0],body:"different film secret"}],"other")
  assert.deepEqual((await search("wardrobe")).map(r=>r.id), ["g"])
  assert.equal((await search("secret")).length,0)
  assert.equal((await search("wardrobe",v(0),'another')).length,0)
  assert.deepEqual((await search("unrelated",v(1))).map(r=>r.id),["e","g"])
  const both = await search("wardrobe",v(1))
  assert.equal(both[0].id,'g')
  assert.ok(both[0].score > both[1].score)
  await assert.rejects(index([{...docs[0],embedding:[1,2]}]),/dimensions/)
  assert.equal((await search("wardrobe")).length,1)
  await query(`select drama_checkpoint('film',1,'{"script_version":"locked","script":"one"}')`)
  await assert.rejects(query("select drama_checkpoint('film',1,'{}')"),/Stale/)
  await assert.rejects(query(`select drama_checkpoint('film',2,'{"script_version":"new"}')`),/script version/)
  await query(`select drama_checkpoint('film',2,'{"script_version":"locked","script":"one"}')`)
  assert.equal((await query("select drama_restore('film') as s"))[0].s.revision,2)
  assert.equal((await query("select drama_restore('film',1) as s"))[0].s.payload.script,'one')
  await assert.rejects(query("delete from drama_private.checkpoints"), /permission denied/)
  await login(bob)
  assert.equal((await query("select * from drama_private.documents")).length,0)
  assert.equal((await search("wardrobe",v(1))).length,0)
  assert.equal((await query("select drama_restore('film') as s"))[0].s,null)
  await assert.rejects(query("insert into drama_private.checkpoints(owner_id,project,revision,payload) values ($1,'film',3,'{}')",[alice]),/row-level security/)
  await index([{...docs[0],body:'different owner'}])
  await login(alice)
  assert.equal((await search("wardrobe")).length,1)
  await index([docs[1]])
  assert.equal((await search("wardrobe")).length,0)
  if (process.argv[2]) {
    const [corpus,emb,phrase] = JSON.parse(readFileSync(process.argv[2],"utf8"))
    await index(corpus)
    const result = await query("select id from drama_search('film','demo',$1,$2,$3,5)", [phrase, JSON.stringify(emb),corpus[0].encoder])
    console.log("BGE",result)
    assert.ok(result.some(row => row.id === "repair/identity"))
  }
  console.log('PASS: migration, anonymous denial, owner isolation, scopes, vector dimensions, fusion, replacement, version history')
} catch(e) {
  console.error(e.message, e.detail, e.position, e.where)
  process.exitCode=1
} finally {
  await db.close()
}
