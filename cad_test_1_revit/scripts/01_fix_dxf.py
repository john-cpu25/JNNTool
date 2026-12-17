import sys
lines = open(sys.argv[1],'rb').read().split(b'\r\n')
out=[]; i=0; n=len(lines)
while i < n-1:
    code=lines[i].strip(); val=lines[i+1]; i+=2
    try: int(code)
    except ValueError:
        # stray continuation of previous value
        out[-1] += b' ' + lines[i-2]; i -= 1; continue
    out += [code, val]
open(sys.argv[2],'wb').write(b'\r\n'.join(out)+b'\r\n')
