# usage: sweep.sh sink... ; writes scratchpad/sweep.json
S=/tmp/claude-1000/s/697660614115/scratchpad
cp $S/sweep_test.py tests/test_zz_sweep.py
echo "$@" > tests/_sweep.txt
verify/test.sh tests/test_zz_sweep.py -s > $S/sweep.out 2>&1
rm tests/test_zz_sweep.py tests/_sweep.txt
python3 - <<'P'
import json, collections
S='/tmp/claude-1000/s/697660614115/scratchpad'
line=next((l for l in open(S+'/sweep.out') if l.lstrip('.').startswith('SWEEP')),None)
if line is None:
    print(open(S+'/sweep.out').read()[-3000:]); raise SystemExit(1)
rows=json.loads(line[line.index('SWEEP')+5:])
json.dump(rows,open(S+'/sweep.json','w'))
c=collections.Counter((r[0],r[3],r[4]) for r in rows)
for k,v in sorted(c.items()): print(k,v)
for sink in sorted({r[0] for r in rows}):
    bad=[r for r in rows if r[0]==sink and r[4]=='contradicted']
    if bad:
        print('CONTRADICTED',sink,'flows:',sorted({r[2] for r in bad}),'sources:',len({r[1] for r in bad}), bad[0][5][:150])
P
