"""Check the exact TEST artifacts outside the checkout."""
import hashlib,json,subprocess,os,sys,tempfile,zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
 root=Path(d)
 digests=set()
 for folder,suffix in [('desktop','.mcpb'),('claude','-claude-code.zip'),('portable','-TEST.zip')]:
  with zipfile.ZipFile(out/('kismet-operators-0.3.8'+suffix)) as z:
   assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
   assert all(not Path(k).is_absolute() and '..' not in Path(k).parts for k in z.namelist())
   assert all('node_modules/' not in k and 'evals/' not in k and not k.endswith('.env') for k in z.namelist())
   assert len([k for k in z.namelist() if k.endswith('/SKILL.md')])==(0 if folder=='desktop' else 6)
   for name in z.namelist():
    if name.endswith('plugin.json') or name=='manifest.json':
     assert json.loads(z.read(name))['version']=='0.3.8'
   digests.add(hashlib.sha256(z.read('server/index.cjs')).hexdigest())
   z.extractall(root/folder)
 assert len(digests)==1
 subprocess.run(['node','--test','test.mjs'],cwd=here,env={**os.environ,'TEST_ROOT':str(root)},check=True)
 tools=json.loads((root/'tools.json').read_text())['tools']
 expected=set('list_my_collections get_guide list_properties get_property list_groups get_group search_properties get_stay_quote get_open_capacity review_saved_audience preview_audience_graph get_site_installation_plan find_apps get_app review_app_installation request_app_installation list_smart_cards_placements preview_smart_cards_move compare_smart_cards_order'.split())
 assert len(tools)==len(expected) and {t['name'] for t in tools}==expected
 for t in tools:
  assert t['title'] and t['description'] and t['annotations']['openWorldHint'] is False
  assert t['annotations']['readOnlyHint']==(t['name']!='request_app_installation')
  assert t['outputSchema']['properties']['mode']['const']=='SYNTHETIC_TEST'
  assert not {'tool','operation','args','arguments'}.intersection(t['inputSchema']['properties'])
 (out/'tools.json').write_bytes((root/'tools.json').read_bytes())
 print('Same server across all packages',digests.pop())
 print('Matched 19 reviewed local names. No hosted auth or marketplace result implied.')
