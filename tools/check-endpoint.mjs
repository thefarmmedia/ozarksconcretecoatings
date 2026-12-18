import {receive} from '../netlify/functions/occ-intake.mjs'
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
const key=randomUUID()
const map=new Map()
const store=()=>({get:k=>map.get(k),setJSON(k,v,opts){
  assert.equal(opts.onlyIfNew,true)
  if(map.has(k))return {modified:false}
  map.set(k,v)
  return {modified:true}
}})
const data={id:'1234567890abcdef',city:'Springfield',type:'Garage',color:'Creekbed',state:'MO',title:'Fixture',caption:'Test',published:'2026-12-01',facebook:'https://www.facebook.com/ozarksconcretecoatings/posts/fixture',clean:['testDriveId1234']}
async function test(status,d=data,secret=key){
  const req=new Request('https://example.invalid',{method:'POST',headers:{authorization:'Bearer '+secret},body:JSON.stringify(d)})
  assert.equal((await receive(req,key,store)).status,status)
}
await test(401,data,'bad')
await test(422,{...data,clean:[]})
await test(422,{...data,clean:['https://example.invalid']})
await test(202)
await test(200)
await test(409,{...data,city:'Ozark'})
assert.equal(map.size,1)
console.log('PASS auth, clean references, queue, replay and conflict')
