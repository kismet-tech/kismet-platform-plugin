"""Generate external TEST artifacts only. Does not change the marketplace or hosted endpoint."""
import json,subprocess,hashlib,sys,zipfile,tempfile
from pathlib import Path
here=Path(__file__).resolve().parent
repo=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
source=repo/'plugins/kismet-operators'
def j(data):return (json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode()
def read(path):return json.loads((source/path).read_text())
def pack(filename,parts):
 path=out/filename
 with zipfile.ZipFile(path,'w') as z:
  for k,v in sorted(parts.items()):
   assert isinstance(v,bytes) and not k.startswith('/') and '..' not in k.split('/')
   assert all(x not in v for x in (b'/Users/',b'/private/tmp/',b'https://kismet.travel/user-mcp',b'Bearer '))
   info=zipfile.ZipInfo(k,(2026,12,20,0,0,0))
   info.external_attr=0o100644<<16
   z.writestr(info,v,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(path) as z:assert z.testzip() is None and len(z.namelist())==len(parts)
 print(hashlib.sha256(path.read_bytes()).hexdigest(),filename)
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp)
 subprocess.run([str(here/'node_modules/.bin/esbuild'),'server.mjs','--bundle','--platform=node','--format=cjs','--target=node20','--preserve-symlinks','--legal-comments=inline','--outfile='+str(tmp/'index.cjs'),'--metafile='+str(tmp/'meta.json')],cwd=here,check=True)
 notices=[]
 for lib in sorted(set('/'.join(k.split('node_modules/')[-1].split('/')[:2 if k.split('node_modules/')[-1].startswith('@') else 1]) for k in json.loads((tmp/'meta.json').read_text())['inputs'] if 'node_modules/' in k)):
  folder=here/'node_modules'/lib
  notices.append(lib+' '+json.loads((folder/'package.json').read_text())['version']+'\n'+(folder/'LICENSE').read_text())
 bundle={'server/index.cjs':(tmp/'index.cjs').read_bytes(),'server/THIRD-PARTY-NOTICES.txt':'\n\n'.join(notices).encode()}
version='0.3.8'
description='Try Kismet for Operators with sample homes, guestbook segments, stay quotes and Smart Cards. Local TEST only. No customer data, live edits or sends.'
claude=read('.claude-plugin/plugin.json')
assert claude['name']=='kismet-operators' and claude['version']=='0.3.7'
claude.update(version=version,description=description)
codex=read('.codex-plugin/plugin.json')
codex.update(version=version,description=description,license='Proprietary')
interface=codex['interface']
interface.update(displayName='Kismet for Operators TEST',shortDescription='Test your hospitality workflow',longDescription=description,defaultPrompt=['Show me which Tidewren Demo homes need listing work.','Which past summer guests have not rebooked, and how many can we email?','Show me Juniper Cottage first on the homepage without saving anything.'])
assert len(interface['shortDescription'])<=30
interface['websiteURL']='https://kismet.travel/'
portable={'$schema':'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json',**claude,'extensions':{'com.openai':{'interface':interface}}}
def config(root):
 return {'mcpServers':{'kismet-operators-test':{'type':'stdio','command':'node','args':[root+'/server/index.cjs']}}}
files={**bundle,**{k:(source/k).read_bytes() for k in ['assets/kismet-icon.png','assets/kismet-logo.png']}}
for skill in sorted((here/'skills').glob('*/SKILL.md')):
 files[skill.relative_to(here).as_posix()]=skill.read_bytes()
assert len(list((here/'skills').glob('*/SKILL.md')))==6
pack('kismet-operators-0.3.8-TEST.zip',{**files,'plugin.json':j(portable),'mcp.json':j({'$schema':'https://agent-plugins.org/schemas/1.0.0/mcp.schema.json',**config('${PLUGIN_ROOT}')}),'.codex-plugin/plugin.json':j(codex),'.mcp.json':j(config('${PLUGIN_ROOT}'))})
pack('kismet-operators-0.3.8-claude-code.zip',{**files,'.claude-plugin/plugin.json':j(claude),'.mcp.json':j(config('${CLAUDE_PLUGIN_ROOT}'))})
desktop={'manifest_version':'0.3','name':'kismet-operators-test','display_name':'Kismet for Operators TEST','version':version,'description':description,'author':claude['author'],'icon':'icon.png','license':'Proprietary','server':{'type':'node','entry_point':'server/index.cjs','mcp_config':{'command':'node','args':['${__dirname}/server/index.cjs']}}}
pack('kismet-operators-0.3.8.mcpb',{**bundle,'icon.png':files['assets/kismet-icon.png'],'manifest.json':j(desktop)})
