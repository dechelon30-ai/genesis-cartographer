"""Verify the explicitly public payload. No publishing or network access."""
import hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ALLOW={
 '.gitignore','LICENSE','README.md','RELEASE.md',
 'demo/app.mjs','demo/index.html','demo/package.json','demo/packet.json','demo/reference.svg','demo/scene.json','demo/scene.mjs',
 'demo/vendor/THREE-LICENSE.txt','demo/vendor/three.core.min.js','demo/vendor/three.module.min.js',
 'scripts/make_demo_reference.py','scripts/packet.py','scripts/release_guard.py',
 'skills/genesis/references/cartographer.md','skills/genesis/SKILL.md','tests/test_packet.py','tests/test_scene.mjs'
}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 files={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.relative_to(ROOT).parts}
 errors=[]
 if files!=ALLOW|{'MANIFEST.sha256'}:errors.append({'unexpected':sorted(files-(ALLOW|{'MANIFEST.sha256'})),'missing':sorted(ALLOW-files)})
 for rel in ALLOW:
  p=ROOT/rel
  if p.is_symlink() or not p.resolve().is_relative_to(ROOT):errors.append('Symlink/outside: '+rel)
  if not p.is_file():continue
  if rel.startswith('demo/vendor/'):continue
  s=p.read_text(encoding='utf-8')
  # Detect absolute workstation paths, private credentials and accidental sensitive data.
  for pattern in (r'(?i)\b[A-Z]:[\\/](?:Users|projects|private)[\\/]',r'(?i)/(?:home|workspace|Users)/[\w.-]+/',r'(?i)\b(?:sk|ghp|github_pat)_[A-Za-z0-9_-]{20,}',r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',r'(?i)\b(?:api_key|access_token|password)\s*[:=]\s*["\'][^"\']{8,}'):
   if rel!='scripts/release_guard.py' and re.search(pattern,s):errors.append('Potential private data: '+rel)
 m=ROOT/'MANIFEST.sha256'
 if m.is_file():
  rows={}
  for l in m.read_text().splitlines():
   sha,rel=l.split('  ',1)
   if rel in rows:errors.append('Duplicate manifest path')
   rows[rel]=sha
  if set(rows)!=ALLOW:errors.append('Manifest allowlist mismatch')
  for rel,sha in rows.items():
   if rel not in ALLOW or not (ROOT/rel).is_file() or digest(ROOT/rel)!=sha:errors.append('Checksum mismatch: '+rel)
 if not (ROOT/'demo/vendor/THREE-LICENSE.txt').is_file():errors.append('Missing third-party license')
 result={'ok':not errors,'payload_files':len(ALLOW),'errors':errors,'publishes_files':False}
 print(json.dumps(result,indent=2));return 0 if not errors else 1
if __name__=='__main__':sys.exit(main())
