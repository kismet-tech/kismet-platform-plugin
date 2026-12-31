import { Server } from '@modelcontextprotocol/sdk/server/index.js'
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js'
import { ListToolsRequestSchema, CallToolRequestSchema } from '@modelcontextprotocol/sdk/types.js'
import {installedTask,eligible} from './adapter.mjs'
import {profile,failure} from './core.mjs'
import {sample} from './sample.mjs'
const services=sample()
const runtime=profile(services)
const instructions='Local Kismet for Operators 0.3.8 TEST. All data and actions are synthetic. Results reset at restart. State that this is a simulation. Find the assigned collection first. Keep hypothetical previews distinct from stored data. Ask for explicit confirmation before requesting access. A pending request is not an install. No live access, publishing, booking or sending.'
const server=new Server({name:'kismet-operators-test',version:'0.3.8'},{capabilities:{tools:{}},instructions})
server.setRequestHandler(ListToolsRequestSchema,async()=>{
 const installed=await eligible(services.active,services.context,undefined)
 return {tools:runtime.tools.filter(t=>installed||!installedTask(t.name)).map(t=>({...t,description:'Local sample only. '+t.description,outputSchema:{...t.outputSchema,properties:{...t.outputSchema.properties,mode:{type:'string',const:'SYNTHETIC_TEST'}},required:[...t.outputSchema.required,'mode']}}))}
})
server.setRequestHandler(CallToolRequestSchema,async({params})=>{
 const {name,arguments:args={}}=params
 const result=await runtime.call(services.context,name,args)
 if(!result?.content?.length)return failure()
 const label='Kismet TEST · simulated data only. '
 const data=result.structuredContent
 return {...result,content:result.content.map(item=>({...item,text:label+item.text})),...data&&{structuredContent:{...data,mode:'SYNTHETIC_TEST'}}}
})
server.connect(new StdioServerTransport()).catch(()=>{process.exitCode=1})
