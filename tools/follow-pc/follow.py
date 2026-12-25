#!/usr/bin/env python3
"""Carries Brawl Online for Wii to a new PC release of Brawl Online. Linux or WSL, python3, git and make. See README.md here.

  follow.py check       is there a newer PC release than the live Wii game?
  follow.py build       merge and build the newest PC release. A conflict stops with the files to fix (exit 3)
  follow.py resume      after the conflicts are fixed by hand: go on and build
  follow.py rebuild     build the game that is in this repository again and compare it byte for byte
  follow.py publish --tested    commit and push the result; GitHub signs it and puts it live (about 30 seconds)
  follow.py verify      wait until the live game is the one built

Everything happens in ./work (WORK=/some/folder to change it). Nothing is public before `publish`."""
import argparse,hashlib,json,os,re,shutil,subprocess as sp,sys,time,urllib.request
from pathlib import Path
UP='https://github.com/sarahkittyy/brawlonline.net.git'; UPAPI='https://api.github.com/repos/sarahkittyy/brawlonline.net/'
FEED='https://brawlonline.net/updates/launcher/latest.yml'
WII='seiiimy/brawl-online-wii'; LIVE='crossplay/input-session'
STATUS='https://brawl-wii-updates.firescribe-share-worker.workers.dev/release/game-status'
PLAYER='game-code/PPOnline/source/wii/player.cpp'; VERSION=re.compile(r'"(\d+\.\d+\.\d+)","0\.1\.0-wii"')
# what a console contains or talks to: any change here needs real matches first
RISK=('game-code/PPOnline/','game-code/PPOnlineLoader/','game-code/lib/','game-code/build.sh','core/','dolphin/Source/Core/Core/Online/','dolphin/Source/Core/Core/Rollback/',
      'server/crates/mm/','server/crates/common/','server/crates/accounts/','server/config/','dolphin/Data/Sys/Rollback/','dolphin/Externals/enet','tools/gamecode/')
SAFE=re.compile(r'(^|/)(tests?|docs)/|\.md$|_test\.(rs|cpp|py)$')
W=Path(os.environ.get('WORK','work')).resolve()
BUDGET=592000   # a Wii has no more: see README.md, Memory
def run(*a,cwd=None,ok=False,**k):
    r=sp.run([str(x) for x in a],cwd=cwd,capture_output=True,**k)
    if r.returncode and not ok: raise SystemExit('failed: '+' '.join(str(x) for x in a)[:160]+'\n'+(r.stderr or r.stdout).decode(errors='replace')[-800:])
    return r
def git(d,*a,**k): return run('git','-c','core.autocrlf=false','-c','core.editor=true','-C',d,*a,**k)
ME=('-c','user.name=wii-port','-c','user.email=wii-port@localhost')   # the work commits, which never leave this folder
def git_work(d,*a,**k): return run('git','-c','core.autocrlf=false','-c','core.editor=true',*ME,'-C',d,*a,**k)
def out(d,*a): return git(d,*a).stdout.decode().strip()
def web(url,tries=4):
    for n in range(tries):
        try:
            h={'User-Agent':'brawl-wii-autoupdate'}
            if 'api.github.com' in url and os.environ.get('GITHUB_TOKEN'): h['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
            return urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=30).read()
        except Exception:
            if n==tries-1: raise
            time.sleep(3*(n+1))
sha=lambda b:hashlib.sha256(b).hexdigest()
num=lambda v:tuple(map(int,v.split('.')))
def wii_url(): return os.environ.get('WII_URL','https://github.com/'+WII+'.git')   # your own git sign-in is used to push
def feed():
    t=web(FEED).decode(); v=re.search(r'^version:\s*[\'"]?(\d+\.\d+\.\d+)',t,re.M)
    if not v: raise SystemExit('no version in the PC update feed')
    return v[1]
def release_commit(version,wf):
    """The commit of a PC release: its workflow run's number is in its version (client.yml)."""
    minor=re.search(r'VERSION_MINOR: "([\d.]+)"',wf)[1]; first=int(re.search(r'VERSION_FIRST_RUN: "(\d+)"',wf)[1])
    if version.rsplit('.',1)[0]!=minor: raise SystemExit('the PC version scheme changed: '+version)
    want=first+int(version.rsplit('.',1)[1])
    for page in range(1,6):
        runs=json.loads(web(UPAPI+f'actions/workflows/client.yml/runs?branch=main&per_page=100&page={page}'))['workflow_runs']
        for r in runs:
            if r['run_number']==want: return r['head_sha']
        if not runs: break
    raise SystemExit(f'no build number {want} for {version}')
def clone(url,d,*a):
    if not (d/'.git').exists(): run('git','-c','core.autocrlf=false','clone','-q','--no-checkout',*a,url,d)
    return d
def wii_repo(ref=LIVE):
    d=clone(wii_url(),W/'wii','--filter=blob:none'); git(d,'fetch','-q','origin',ref); git(d,'checkout','-q','-f','--detach','FETCH_HEAD'); return d
def upstream():
    d=clone(os.environ.get('UPSTREAM_URL',UP),W/'up','--filter=blob:none'); git(d,'fetch','-q','origin','main'); return d
def base_of(wii):
    p=wii/'gameplay/upstream.json'
    if p.exists(): return json.loads(p.read_text())['commit']
    m=re.search(r'brawlonline\.net commit ([0-9a-f]{8,40})',(wii/'UPDATES.md').read_text(encoding='utf8'))
    if not m: raise SystemExit('the Wii repository does not say which upstream commit it is built from')
    return m[1]
def check(a=None):
    d=wii_repo(); live=VERSION.search((d/PLAYER).read_text(encoding='utf8'))[1]; pc=feed()
    return dict(pc=pc,wii=live,newer=num(pc)>num(live))
def build(a):
    W.mkdir(exist_ok=True); wii=wii_repo(a.wii or LIVE); up=upstream(); base=out(up,'rev-parse',(a.base or base_of(wii))+'^{commit}')
    version=a.version or feed()
    to=a.to or release_commit(version,git(up,'show','origin/main:.github/workflows/client.yml').stdout.decode())
    git(up,'cat-file','-e',to+'^{commit}',ok=True).returncode and git(up,'fetch','-q','origin',to)
    to=out(up,'rev-parse',to+'^{commit}')
    if git(up,'merge-base','--is-ancestor',base,to,ok=True).returncode: raise SystemExit('the release is not newer than the Wii port\'s base')
    res=W/'result'; shutil.rmtree(res,ignore_errors=True); res.mkdir()
    info=dict(version=version,commit=to,base=base,wii=out(wii,'rev-parse','HEAD'))
    changed=[f for f in out(up,'diff','--name-only',base,to).splitlines() if f]
    info['risk']=[f for f in changed if f.startswith(RISK) and not SAFE.search(f)]
    # the port as one commit on its old base, then carried to the release
    git(up,'checkout','-q','-f','--detach',base); git(up,'clean','-qfdx','-e','toolchains')
    git(up,'apply','--index','--whitespace=nowarn',wii/'wii-native.patch'); git_work(up,'commit','-q','-m','Wii port'); port=out(up,'rev-parse','HEAD')
    git(up,'checkout','-q','-f','--detach',to)
    r=git_work(up,'cherry-pick',port,ok=True)
    if r.returncode:
        info['conflicts']=out(up,'diff','--name-only','--diff-filter=U').splitlines()
        (res/'info.json').write_text(json.dumps(info,indent=1)); print(json.dumps(info,indent=1))
        print('\nBoth sides changed these files. Fix each <<<<<<< block in',up,'\n  '+'\n  '.join(info['conflicts'])+'\nthen run: follow.py resume'); raise SystemExit(3)
    return finish(up,wii,res,info)
def resume(a):
    up=W/'up'; res=W/'result'; info=json.loads((res/'info.json').read_text()); left=[]
    for f in info.get('conflicts',[]):
        if (up/f).exists() and re.search(rb'^(<<<<<<<|>>>>>>>|\|\|\|\|\|\|\|) ',(up/f).read_bytes(),re.M): left.append(f)
    if left: raise SystemExit('conflict marks left in:\n  '+'\n  '.join(left))
    if git(up,'rev-parse','-q','--verify','CHERRY_PICK_HEAD',ok=True).returncode==0:
        git(up,'add','--',*info['conflicts']); git_work(up,'cherry-pick','--continue')
    changed=[f for f in out(up,'diff','--name-only').splitlines() if f]          # later fixes, for the build
    if changed: git(up,'add','--',*changed); git_work(up,'commit','-q','--amend','--no-edit')
    return finish(up,W/'wii',res,info)
def rebuild(a):
    W.mkdir(exist_ok=True); wii=wii_repo(a.wii or LIVE); up=upstream(); want=json.loads((wii/'gameplay/upstream.json').read_text()); res=W/'rebuild'; shutil.rmtree(res,ignore_errors=True); res.mkdir()
    git(up,'checkout','-q','-f','--detach',want['commit']); git(up,'clean','-qfdx','-e','toolchains'); git(up,'apply','--index','--whitespace=nowarn',wii/'wii-native.patch'); submodules(up)
    got=compile_plugin(up,res,dict(version=want['version'])); print('repository',want['plugin'],'\nbuilt here',got); print('SAME' if got==want['plugin'] else 'DIFFERENT'); raise SystemExit(got!=want['plugin'])
def submodules(up): git(up,'submodule','update','-q','--init','--recursive','--depth','1','game-code/lib/BrawlHeaders','dolphin/Externals/enet/enet','dolphin/Externals/xxhash/xxHash')
def finish(up,wii,res,info):
    version=info['version']; to=info['commit']
    p=up/PLAYER; t=p.read_bytes().decode(); n=VERSION.findall(t)
    if len(n)!=1: raise SystemExit('player.cpp: the version is not where it was')
    if n[0]!=version: p.write_bytes(t.replace(f'"{n[0]}","0.1.0-wii"',f'"{version}","0.1.0-wii"').encode()); git(up,'add',PLAYER); git_work(up,'commit','-q','--amend','--no-edit')
    submodules(up)
    info['plugin']=compile_plugin(up,res,info)
    patch=git(up,'diff','--binary',to,'HEAD').stdout; (res/'wii-native.patch').write_bytes(patch)
    # the files the Wii repository keeps beside the patch
    mirror={}
    for f in out(wii,'ls-files','game-code').splitlines():
        if '/tests/' in f or not (up/f).is_file(): continue
        b=(up/f).read_bytes()
        if b!=(wii/f).read_bytes(): mirror[f]=1; q=res/'files'/f; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(b)
    info['mirrored']=sorted(mirror)
    (res/'info.json').write_text(json.dumps(info,indent=1)); print(json.dumps(info,indent=1)); return info
def compile_plugin(up,res,info):
    if not (up/'toolchains/MANIFEST.json').exists(): run(sys.executable,'tools/gamecode/setup_toolchain.py',cwd=up)
    env=dict(os.environ,WII_NATIVE='1',WII_PLAYER='1',WII_STAGING='0',PYTHON=sys.executable,MAKEFLAGS='-j4')
    r=run('bash','build.sh',cwd=up/'game-code',ok=True,env=env); log=(r.stdout+r.stderr).decode(errors='replace'); (res/'build.log').write_text(log,encoding='utf8')
    asks=re.search(r'PPOnline\.rel: asks (\d+) bytes',log)
    if r.returncode or not asks: raise SystemExit('the plugin does not build:\n'+log[-1500:])
    if int(asks[1])>BUDGET: raise SystemExit(f'the plugin asks for {asks[1]} bytes, {int(asks[1])-BUDGET} too many: README.md, Memory')
    b=(up/'game-code/PPOnline/PPOnline.rel').read_bytes()
    if b[:4]!=bytes.fromhex('00005051') or b'plugins/bo-player.bin' not in b or b'bo-test.bin' in b or b'mm.brawlonline.net' not in b or info['version'].encode() not in b:
        raise SystemExit('this is not a player build')
    (res/'PPOnline.rel').write_bytes(b); info['asks']=int(asks[1]); return sha(b)
def publish(a):
    res=W/'result'; i=json.loads((res/'info.json').read_text()); rel=(res/'PPOnline.rel').read_bytes()
    if sha(rel)!=i['plugin']: raise SystemExit('the plugin changed after it was built')
    if i['risk'] and not a.tested: raise SystemExit('this release changed what a console talks to: matches first')
    wii=wii_repo()
    if out(wii,'rev-parse','HEAD')!=i['wii']: raise SystemExit('the Wii repository moved on meanwhile: build again')
    if not num(i['version'])>num(VERSION.search((wii/PLAYER).read_text(encoding='utf8'))[1]): raise SystemExit('nothing newer to publish')
    for f in i['mirrored']: shutil.copyfile(res/'files'/f,wii/f)
    shutil.copyfile(res/'wii-native.patch',wii/'wii-native.patch'); shutil.copyfile(res/'PPOnline.rel',wii/'gameplay/PPOnline.rel')
    (wii/'gameplay/upstream.json').write_text(json.dumps(dict(commit=i['commit'],version=i['version'],plugin=i['plugin']),indent=1)+'\n')
    files=i['mirrored']+['wii-native.patch','gameplay/PPOnline.rel','gameplay/upstream.json']; git(wii,'add','--',*files)
    why='Matches against the PC client passed.' if i['risk'] else 'Nothing a console contains or talks to changed.'
    git(wii,'commit','-q','-m',f"Follow PC {i['version']} ({i['commit'][:8]})\n\n{why}\nBuilt with tools/follow-pc, plugin {i['plugin'][:16]}.")
    if a.dry: print('would push',out(wii,'show','--stat','--format=%an %s','HEAD')); return
    git(wii,'push','-q','origin','HEAD:refs/heads/'+LIVE); print('pushed',out(wii,'rev-parse','HEAD'))
def verify(a):
    want=json.loads((W/'result/info.json').read_text())['plugin']
    for _ in range(60):
        s=json.loads(web(STATUS))
        if s.get('digest')==want: print('live: game',s['version'],want); return
        time.sleep(15)
    raise SystemExit('not live after 15 minutes: the last good game is still served. Look at the Publish Wii run.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('what',choices=('check','build','resume','rebuild','publish','verify'))
    for o in ('to','version','base','wii'): ap.add_argument('--'+o)
    ap.add_argument('--tested',action='store_true'); ap.add_argument('--dry',action='store_true'); a=ap.parse_args()
    W.mkdir(exist_ok=True)
    if a.what=='check': print(json.dumps(check()))
    else: dict(build=build,resume=resume,rebuild=rebuild,publish=publish,verify=verify)[a.what](a)
