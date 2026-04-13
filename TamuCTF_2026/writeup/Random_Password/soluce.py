from pwn import *

context.log_level = "debug"
io = remote("streams.tamuctf.com", 443, ssl=True, sni="random-password")

password = "00000000000000000000000000000007feefffffffffffffffffffffdfffffde"
io.sendline(password.encode())
io.interactive(prompt="")
