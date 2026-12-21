import test from 'node:test'
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {Client} from '@modelcontextprotocol/sdk/client/index.js'
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js'
import {Server} from '@modelcontextprotocol/sdk/server/index.js'
import {InMemoryTransport} from '@modelcontextprotocol/sdk/inMemory.js'
import * as schemas from '@modelcontextprotocol/sdk/types.js'
import {registerAppTools} from './adapter.mjs'
import {sample} from './sample.mjs'
const scope={collection_slug:'tidewren-demo'},harbor={collection_slug:'harbor-demo'},target={...scope,app:'smart-cards',environment:'TEST'},other={...target,...harbor}
const at={placement_id:'homepage',revision:4}
const client=()=>new Client({name:'offline-check',version:'1.0.0'})
for(const host of ['desktop','claude','portable'])test(host+' starts from archive with 19 named tools and exercises every tool',async t=>{
 const folder=resolve(process.env.TEST_ROOT,host)
 const read=f=>JSON.parse(readFileSync(resolve(folder,f)))
 const cfg=host==='desktop'?read('manifest.json').server.mcp_config:read(host==='portable'?'mcp.json':'.mcp.json').mcpServers['kismet-operators-test']
 const root={desktop:'${__dirname}',claude:'${CLAUDE_PLUGIN_ROOT}',portable:'${PLUGIN_ROOT}'}[host]
 assert.equal(cfg.args[0],root+'/server/index.cjs')
 const c=client()
 await c.connect(new StdioClientTransport({command:cfg.command,args:cfg.args.map(v=>v.replace(root,folder)),cwd:folder,env:{PATH:process.env.PATH}}))
 t.after(()=>c.close())
 assert.equal(c.getServerVersion().version,'0.3.8')
 const {tools}=await c.listTools()
 if(host==='desktop')writeFileSync(resolve(process.env.TEST_ROOT,'tools.json'),JSON.stringify({tools},null,2))
 const names=tools.map(t=>t.name).sort()
 assert.equal(names.length,19)
 assert.deepEqual(tools.filter(t=>!t.annotations.readOnlyHint).map(t=>t.name),['request_app_installation'])
 assert.ok(tools.every(t=>t.annotations.destructiveHint===false&&t.inputSchema.additionalProperties===false&&t.outputSchema.additionalProperties===false))
 const seen=new Set()
 const call=async (name,args={})=>{
  const r=await c.callTool({name,arguments:args})
  assert.ok(!r.isError,name+' '+r.content[0].text)
  assert.equal(r.structuredContent.mode,'SYNTHETIC_TEST')
  assert.match(r.content[0].text,/simulated/)
  seen.add(name)
  return r.structuredContent
 }
 const reject=async (name,args)=>{const r=await c.callTool({name,arguments:args});assert.ok(r.isError,name);assert.equal(r.structuredContent,undefined)}
 assert.equal((await call('list_my_collections')).collections.length,2)
 assert.ok((await call('get_guide',{topic:'smart-cards'})).instructions.includes('installation'))
 const page=await call('list_properties',{...scope,limit:1})
 assert.equal((await call('list_properties',{...scope,cursor:page.next_cursor})).homes.length,2)
 const hidden=(await call('list_properties',{...scope,published:false})).homes
 assert.equal(hidden.length,1)
 const home=await call('get_property',{...scope,property_slug:hidden[0].property_slug,nearby_suggestions:true})
 assert.equal(home.display_name,null);assert.equal(home.nearby.length,0);assert.equal(home.suggestions.length,1)
 assert.equal((await call('list_groups',scope)).lines.length,2)
 assert.equal((await call('get_group',{...scope,group_slug:'winter'})).layout,'none')
 assert.equal((await call('get_group',{...scope,group_slug:'shore'})).public_visibility,'unverified')
 const stay={...scope,check_in:'2027-01-01',check_out:'2027-01-03',guests:3,pets:true}
 const results=await call('search_properties',stay)
 assert.equal(results.stays.length,1)
 const q=await call('get_stay_quote',{...stay,property_slug:'juniper'})
 assert.deepEqual(q.quote,results.stays[0]);assert.equal(q.quote.total_cents,38500)
 assert.equal((await call('get_stay_quote',{...stay,property_slug:'spruce'})).available,false)
 await reject('search_properties',{...stay,check_in:'2027-02-31',check_out:'2027-03-06'})
 const cap=await call('get_open_capacity',{...scope,from:stay.check_in,to:stay.check_out})
 assert.equal(cap.open_home_nights,4)
 assert.equal((await call('review_saved_audience',{...scope,audience_id:'archived'})).audiences[0].email_reach,0)
 const cohort=await call('preview_audience_graph',{...scope,name:'Summer',filters:{past_summer:true,exclude_rebooked:true}})
 assert.deepEqual([cohort.matched,cohort.opted_in,cohort.opted_out,cohort.unknown,cohort.suppressed_opt_ins,cohort.email_reach,cohort.saved],[12,7,3,2,2,5,false])
 assert.equal((await call('get_site_installation_plan',{...scope,origin:'https://example.invalid',framework:'Next.js'})).verified,false)
 await reject('list_properties',{collection_slug:'outside'})
 await reject('review_saved_audience',{...harbor,audience_id:'summer'})
 for(const name of ['search','execute','send_email','call_app_tool','publish_placement'])await reject(name,{})
 assert.equal((await call('find_apps',{...scope,environment:'TEST',query:'show my featured homes'})).apps[0].installed,true)
 const app=await call('get_app',target)
 const pin={...target,installation_id:app.installation_id,release:app.release}
 assert.ok((await call('get_app',pin)).skill.markdown)
 const {homes}= (await call('list_smart_cards_placements',pin)).placements[0]
 const move={...pin,...at,home_id:homes[1].home_id,position:1}
 const preview=await call('preview_smart_cards_move',move)
 assert.equal(preview.changed,false);assert.equal(preview.after[0],homes[1].home_id)
 const diff=await call('compare_smart_cards_order',{...pin,...at})
 assert.deepEqual(diff.draft,preview.before);assert.deepEqual(diff.published,preview.before)
 await reject('preview_smart_cards_move',{...move,revision:2})
 await reject('preview_smart_cards_move',{...move,...harbor})
 await reject('get_app',{...target,environment:'LIVE'})
 const review=await call('review_app_installation',other)
 const request={...other,review_id:review.review_id,request_id:randomUUID(),confirm:true}
 await reject('request_app_installation',{...request,confirm:false})
 await reject('request_app_installation',{...request,review_id:randomUUID()})
 assert.equal((await call('get_app',other)).pending_request_id,undefined)
 for(let i=0;i<2;i++)assert.equal((await call('request_app_installation',request)).status,'pending_owner_approval')
 const pending=await call('get_app',other)
 assert.equal(pending.pending_request_id,request.request_id)
 assert.equal(pending.installed,false)
 assert.equal((await call('get_app',target)).pending_request_id,undefined)
 assert.deepEqual([...seen].sort(),names)
})
test('registration rechecks the installation on list, pinned skill and direct calls',async t=>{
 const service=sample(),s=new Server({name:'test',version:'1'},{capabilities:{tools:{}}})
 let fail=false
 registerAppTools(s,schemas,service.apps,()=>service.context,(ctx,slug)=>{if(fail)throw Error('lookup failed');return service.active(ctx,slug)})
 const [l,r]=InMemoryTransport.createLinkedPair()
 const c=client()
 await s.connect(l);await c.connect(r)
 t.after(async()=>{await c.close();await s.close()})
 const call=(name,args)=>c.callTool({name,arguments:args})
 assert.equal((await c.listTools()).tools.length,7)
 const app=(await call('get_app',target)).structuredContent
 const bound={...target,installation_id:app.installation_id,release:app.release}
 assert.ok((await call('get_app',bound)).structuredContent.skill)
 fail=true
 assert.equal((await c.listTools()).tools.length,4)
 assert.ok((await call('list_smart_cards_placements',bound)).isError)
 fail=false;service.revoke()
 assert.equal((await c.listTools()).tools.length,4)
 assert.ok((await call('get_app',bound)).isError)
 assert.ok((await call('list_smart_cards_placements',bound)).isError)
 assert.equal((await call('get_app',target)).structuredContent.installed,false)
})
