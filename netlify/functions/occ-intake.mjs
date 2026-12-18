import {timingSafeEqual, createHash} from 'node:crypto'

// A queue only. No credentials, remote fetches, or public writes from request data.
export async function receive(request, secret, store) {
  if (request.method !== 'POST') return new Response(null,{status:405})
  if (!secret || secret.length < 32) return new Response(null,{status:503})
  const auth=Buffer.from(request.headers.get('authorization') || '')
  const expected=Buffer.from('Bearer '+secret)
  if (auth.length!==expected.length || !timingSafeEqual(auth,expected)) return new Response(null,{status:401})
  const raw=await request.text()
  if (Buffer.byteLength(raw)>32000) return new Response(null,{status:413})
  let job
  try {job=JSON.parse(raw)} catch {return new Response(null,{status:400})}
  const fields=['id','type','color','city','state','published','title','caption','facebook','clean']
  if (!job || Object.keys(job).length!==fields.length ||
    !fields.slice(0,-1).every(k=>typeof job[k]==='string' && job[k].trim() && job[k].length<=(k==='caption'?4000:220)) ||
    !/^[a-f0-9]{16}$/.test(job.id) || !/^(MO|KS|AR|OK)$/.test(job.state) ||
    !Number.isFinite(Date.parse(job.published)) ||
    !/^https:\/\/www\.facebook\.com\/ozarksconcretecoatings\/posts\/[a-zA-Z0-9]+$/.test(job.facebook) ||
    !Array.isArray(job.clean) || !job.clean.length || job.clean.length>100 ||
    new Set(job.clean).size!==job.clean.length ||
    !job.clean.every(id=>typeof id==='string' && /^[a-zA-Z0-9_-]{12,128}$/.test(id)))
    return new Response(null,{status:422})
  const digest=createHash('sha256').update(JSON.stringify(job,fields)).digest('hex')
  const queue=await store()
  const result=await queue.setJSON(job.id,{digest,job,status:'review'},{onlyIfNew:true})
  if (!result.modified) {
    const prior=await queue.get(job.id,{type:'json'})
    return new Response(null,{status:prior?.digest===digest?200:409})
  }
  return Response.json({id:job.id,status:'review'},{status:202})
}

export default request=>receive(request,process.env.OCC_INTAKE_SECRET,async()=>{
  const {getStore}=await import('@netlify/blobs')
  return getStore({name:'occ-intake-review',consistency:'strong'})
})
