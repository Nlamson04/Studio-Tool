"""Local installer; never reinstalls Blender, edits Codex config, or downloads AI models."""
import argparse,json,shutil,subprocess,sys,venv,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPOS={'sfx-skill':'https://github.com/owoevan-dev/sfx-skill.git','music-skill':'https://github.com/owoevan-dev/music-skill.git','ComfyUI':'https://github.com/Comfy-Org/ComfyUI.git','material-maker':'https://github.com/RodZill4/material-maker.git','MengTo-Skills':'https://github.com/MengTo/Skills.git'}
def run(*args): subprocess.run([str(x) for x in args],cwd=ROOT,check=True)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--fetch',nargs='*',choices=list(REPOS)); p.add_argument('--install-skill',action='store_true'); p.add_argument('--test',action='store_true'); args=p.parse_args()
    if sys.version_info<(3,10): raise SystemExit('Python 3.10+ required (3.11/3.12 recommended).')
    env=ROOT/'.venv'; exe=env/('Scripts/python.exe' if sys.platform=='win32' else 'bin/python')
    if not exe.is_file(): venv.EnvBuilder(with_pip=True).create(env)
    run(exe,'-m','pip','install','-r',ROOT/'requirements.txt')
    for n in ('engines','exports','references','workflows'): (ROOT/n).mkdir(exist_ok=True)
    if not (ROOT/'config.json').exists(): shutil.copyfile(ROOT/'config.example.json',ROOT/'config.json')
    if args.fetch is not None:
        if not shutil.which('git'): raise SystemExit('Git is required to fetch tools. Install Git for Windows, then retry.')
        names=args.fetch or ['sfx-skill','ComfyUI','material-maker','MengTo-Skills','music-skill']; fetched={}
        for name in names:
            dst=ROOT/'engines'/name
            if not dst.exists(): run('git','clone','--depth','1',REPOS[name],dst)
            else: print('Preserving existing:',dst)
            if (dst/'.git').exists(): fetched[name]={'repo':REPOS[name],'commit':subprocess.check_output(['git','-C',str(dst),'rev-parse','HEAD'],text=True).strip()}
            if name=='sfx-skill':
                req=dst/'skills'/'sound-effects'/'requirements.txt'
                if req.is_file(): run(exe,'-m','pip','install','-r',req)
                script=dst/'skills'/'sound-effects'/'scripts'/'sfx.py'
                if script.is_file(): run(exe,script,'doctor')
        lock=ROOT/'engines'/'sources.json'; old=json.loads(lock.read_text(encoding='utf-8')) if lock.exists() else {}; old.update(fetched); lock.write_text(json.dumps(old,indent=2),encoding='utf-8')
    if args.install_skill:
        dst=Path.home()/'.agents'/'skills'/'fx-designer-studio'; src=ROOT/'skills'/'fx-designer-studio'
        if dst.exists():
            backup=ROOT/'backups'/('fx-designer-studio-'+time.strftime('%Y%m%d-%H%M%S')); backup.parent.mkdir(exist_ok=True); shutil.move(str(dst),str(backup)); print('Previous skill backed up to',backup)
        shutil.copytree(src,dst); (dst/'studio-root.txt').write_text(str(ROOT),encoding='utf-8'); print('Installed skill:',dst)
    run(exe,'-m','studio.app','--doctor')
    if args.test: run(exe,'-m','tests.smoke')
    print('Local Studio ready. Optional model engines: see README.md.')
if __name__=='__main__': main()
