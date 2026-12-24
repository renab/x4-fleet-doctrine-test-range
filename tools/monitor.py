"""Archive the isolated baseline and process the latest trial automatically."""
import argparse,datetime,gzip,hashlib,shutil,time,sys,re
from pathlib import Path
from report import validated_report

def baseline(file):
    with gzip.open(file) as f:
        header=f.read(8192).split(b'</info>')[0]
    if not re.search(rb'<game [^>]*start="renab_jfr_lab"',header):return False
    with gzip.open(file) as f:
        ships=stations=others=0
        for line in f:
            if line.startswith(b'<component class="ship_'):
                ships+=1
                if b'owner="player"' not in line or b'macro="tie_fighter_mg_macro"' not in line:others+=1
            if line.startswith(b'<component class="station"'):stations+=1
    return ships==1 and not others and not stations

def main():
    p=argparse.ArgumentParser()
    p.add_argument('profile',type=Path)
    p.add_argument('results',type=Path)
    p.add_argument('--timeout',type=int,default=9000)
    args=p.parse_args()
    lab=args.profile.resolve()
    if lab.name!='871010':sys.exit('Refusing non-lab profile')
    log=lab/'logs/JFR.log'
    dest=args.results/datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    dest.mkdir(parents=True,exist_ok=False)
    end=time.monotonic()+args.timeout
    saved=False
    seen=set()
    last=''
    while time.monotonic()<end:
        if not saved:
            for f in sorted((lab/'save').glob('*.xml.gz'),key=lambda x:x.name):
                stamp=(f.name,f.stat().st_size,f.stat().st_mtime_ns)
                if stamp in seen:continue
                try:
                    if baseline(f):
                        target=dest/'JFR-baseline.xml.gz'
                        shutil.copy2(f,target)
                        if not baseline(target):raise ValueError('Baseline changed during copy')
                        print('Verified clean baseline',target,hashlib.sha256(target.read_bytes()).hexdigest(),flush=True)
                        saved=True
                        break
                    seen.add(stamp)
                except (EOFError,OSError):continue
        if log.exists():
            raw=log.read_text(encoding='utf-8-sig',errors='replace')
            session=raw.split('[JFR] loaded')[-1].split('[JFR] trigger')[-1]
            events=[s for s in session.splitlines() if re.search(r'\[JFR\] (batch|begin|end|complete|abort) ',s)]
            if events and last!=events[-1]:
                last=events[-1]
                print(last,flush=True)
            if '[JFR] abort ' in last or '[JFR] complete ' in last:
                (dest/'JFR.log').write_text(session,encoding='utf-8')
                issues=validated_report(dest/'JFR.log',dest)
                print(dest,issues,flush=True)
                return int(bool(issues) or not saved)
        time.sleep(3)
    sys.exit('Timed out waiting for a full range log')
if __name__=='__main__':sys.exit(main())

