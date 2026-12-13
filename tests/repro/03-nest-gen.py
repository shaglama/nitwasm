"""Finding 3: writes the three deep-nesting reproducers (no .wat; wat2wasm can't parse
that depth). python3 -I 03-nest-gen.py 40000 DIR writes 03-nest-blocks.wasm (40,000
nested empty blocks), 03-nest-br-out.wasm (the same, with a br from the innermost to the
outermost) and 03-nest-ifs.wasm (40,000 nested taken ifs). Each exports f returning 7."""
import sys
def leb(n):
    o=bytearray()
    while True:
        b=n&0x7f; n>>=7
        if n: o.append(b|0x80)
        else: o.append(b); return bytes(o)
def sec(i,b): return bytes([i])+leb(len(b))+b
def mod(code):
    body=bytes([0])+code+bytes([0x41,7,0x0b])
    return b'\0asm\1\0\0\0'+sec(1,b'\x01\x60\x00\x01\x7f')+sec(3,b'\x01\x00')+sec(7,b'\x01\x01f\x00\x00')+sec(10,b'\x01'+leb(len(body))+body)
n=int(sys.argv[1]); out=sys.argv[2]
open(f'{out}/03-nest-blocks.wasm','wb').write(mod(bytes([2,0x40])*n+bytes([0x0b])*n))
open(f'{out}/03-nest-br-out.wasm','wb').write(mod(bytes([2,0x40])*n+bytes([0x0c])+leb(n-1)+bytes([0x0b])*n))
open(f'{out}/03-nest-ifs.wasm','wb').write(mod(bytes([0x41,1,4,0x40])*n+bytes([0x0b])*n))
