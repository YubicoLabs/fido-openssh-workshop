#!/usr/bin/env python3

import sys
import base64
import hashlib
import yaml
import struct

def tlvs(data):
  while data:
    t, l = struct.unpack('>hh', data[:4])
    assert t == 0
    v = data[4:4+l]
    data = data[4+l:]
    yield v

def match(data, s):
    assert( data.startswith(s) )
    return data[len(s):]

def readn(data, n):
    return data[0:n], data[n:]

def read(data):
    t, l = struct.unpack('>hh', data[:4])
    assert t == 0
    return data[4:4+l], data[4+l:]

def bits(n):
    return [] if n<1 else [ bool(n&1) ] + bits(n>>1)

def bitnames(n, names):
    return [ name for (bit,name) in zip(bits(n), names) if bit ]

flagnames = [
  'up_required',
  'undefined',
  'uv_required',
  'undefined',
  'force_operation',
  'resident_key',
]

try:
  skfile = sys.argv[1]
  with open(skfile, "rb") as f:
    contents = f.read()
except IndexError:
  print("usage: ", f"{sys.argv[0]} <ssh keyfile>")
  sys.exit(1)
except Exception as e:
  print(e)
  sys.exit(1)

if not contents.isascii():
    print(f"expecting OpenSSH private key file '{ skfile }'", file=sys.stderr)
    sys.exit(1)

lines = contents.decode('utf-8').split('\n')
if(lines[0] != '-----BEGIN OPENSSH PRIVATE KEY-----'):
    print(f"expecting OpenSSH private key file '{ skfile }'", file=sys.stderr)
    sys.exit(1)

b64 = "".join(lines[1:-2])
sshkey=base64.b64decode(b64)

def read_private_key(s):
  result = {}
  keytype,s = read(s)
  result['keytype'] = str(keytype, 'utf-8')
  match keytype:
    case b'sk-ecdsa-sha2-nistp256@openssh.com':
      curve,s = read(s)
      assert(curve == b'nistp256')
      result['curve'] = str(curve, 'utf-8')
      q,s = read(s)
      result['q'] = q.hex()
    case b'sk-ssh-ed25519@openssh.com':
      public_key,s = read(s)
      result['public_key'] = public_key.hex()
    case _:
      print(f"unsupported type '{ keytype.decode() }'", file=sys.stderr)
      sys.exit(1)
  app,s = read(s)
  result['app'] = str(app, 'utf-8')
  flags,s = readn(s,4)
  result['flags_hex'] = flags.hex()
  f = int.from_bytes(flags, byteorder='little')
  result['flags'] = bitnames(f, flagnames)
  length,s = readn(s,1)
  length, = struct.unpack('B', length)
  handle,s = readn(s,length)
  result['handle_hex'] = handle.hex()
  result['handle_b64'] = str(base64.b64encode(handle),'utf-8')
  null,s = read(s)
  assert(null == b'')
  comment, s = read(s)
  result['comment'] = str(comment, 'utf-8')
  return result, s

def openssh_key_v1(s):
  result = {}
  s = match(s, b'openssh-key-v1')
  s = match(s, b'\0')
  ciphername, s = read(s)
  result['ciphername'] = str(ciphername, 'utf-8')
  kdfname, s = read(s)
  result['kdfname'] = str(kdfname, 'utf-8')
  kdfoptions, s = read(s)
  result['kdfoptions_hex'] = kdfoptions.hex()
  n,s = readn(s, 4)
  number_of_keys, = struct.unpack('>i', n)
  assert(number_of_keys==1)
  pubkeys = []
  for x in range(0, number_of_keys):
    pubkey, s = read(s)
    digest = hashlib.sha256(pubkey).digest()
    fingerprint = f"SHA256:{base64.b64encode(digest).decode('utf-8').rstrip('=')}"
    keytype,*rest = tlvs(pubkey)
    key = {
      'keytype': str(keytype, 'utf-8'),
      'sha256_fingerprint': fingerprint,
    }
    match keytype:
      case b'sk-ssh-ed25519@openssh.com':
        (public_key,application) = rest
        key['public_key'] = public_key.hex()
        key['app'] = str(application, 'utf-8')
      case b'sk-ecdsa-sha2-nistp256@openssh.com':
        (curvename,q,application) = rest
        key['curvename'] = str(curvename, 'utf-8')
        key['q'] = q.hex()
        key['app'] = str(application, 'utf-8')
      case _:
        print(f"unsupported key type '{ keytype.decode() }'", file=sys.stderr)
        sys.exit(1)
    pubkeys.append(key)
  result['public_keys'] = pubkeys
  private_keys, s = read(s)
  assert(s == b'')
  x = parse_private_key_list(private_keys, number_of_keys)
  result['private_keys'] = [x]
  return { 'openssh-key-v1': result }

def parse_private_key_list(data, number_of_keys):
  checkint1,data = readn(data,4)
  checkint2,data = readn(data,4)
  if checkint1 != checkint2:
    raise Exception("Cannot decrypt encrypted key files")

  for x in range(0, number_of_keys):
    result, data = read_private_key(data)
  padding = bytes([i+1 for i in range(len(data))])
  assert(padding == data)
  return result

try:
  openssh_keys = openssh_key_v1(sshkey)
  print(yaml.dump(openssh_keys, sort_keys=False))
except Exception as e:
  print(e)
  sys.exit(1)