// Host check of page_core.h: reads commands on stdin, prints hex. Driven by tools/check_page.py.
//   K <hex>                         -> keccak256
//   S <sig hex 64 B>                -> low-s normalized sig
//   E id t kind src btn kc dx dy inj bound conf   (adds an event to the current page)
//   P <devid> seq t0 t1 utc_off <nonce> <prev> owner live model  -> core hex, events hex
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
#include <iostream>
#include <sstream>
#include "../page_core.h"
#include "sha256_host.h"
static std::vector<uint8_t> unhex(const std::string& s) {
  std::vector<uint8_t> o; size_t i = s.rfind("0x", 0) == 0 ? 2 : 0;
  for (; i + 1 < s.size(); i += 2) o.push_back((uint8_t)strtol(s.substr(i, 2).c_str(), nullptr, 16));
  return o;
}
static void hex(const uint8_t* b, size_t n) { for (size_t i = 0; i < n; i++) printf("%02x", b[i]); }
int main() {
  std::string line; std::vector<mp::InEv> ev;
  while (std::getline(std::cin, line)) {
    std::istringstream in(line); std::string c; in >> c;
    if (c == "K") { std::string h; in >> h; auto b = unhex(h); uint8_t o[32]; mp::keccak256(b.data(), b.size(), o); hex(o, 32); printf("\n"); }
    else if (c == "S") { std::string h; in >> h; auto b = unhex(h); mp::lowS(b.data()); hex(b.data(), 64); printf("\n"); }
    else if (c == "E") { mp::InEv e; unsigned long long t; int k, s, b, kc, dx, dy, inj, bd, cf; unsigned id;
      in >> id >> t >> k >> s >> b >> kc >> dx >> dy >> inj >> bd >> cf;
      e.id = id; e.t = t; e.kind = k; e.src = s; e.btn = b; e.key_class = kc; e.dx = dx; e.dy = dy; e.injected = inj; e.bound = bd; e.conf = cf; ev.push_back(e); }
    else if (c == "P") { mp::Page p; std::string dev, nonce, prev, model; unsigned long long seq, t0, t1; long long off; int owner, live;
      in >> dev >> seq >> t0 >> t1 >> off >> nonce >> prev >> owner >> live >> model;
      auto d = unhex(dev), n = unhex(nonce), pv = unhex(prev);
      memcpy(p.device_id, d.data(), 32); memcpy(p.nonce, n.data(), 16); memcpy(p.prev, pv.data(), 32);
      p.seq = seq; p.t0 = t0; p.t1 = t1; p.utc_off = off; p.owner = owner; p.live = live; memcpy(p.model, model.c_str(), 4);
      std::vector<uint8_t> eb(ev.size() * 24); for (size_t i = 0; i < ev.size(); i++) mp::encodeEvent(ev[i], eb.data() + 24 * i);
      sha256_host(eb.data(), eb.size(), p.ev_hash);
      mp::count(p, ev.data(), (int)ev.size());
      uint8_t core[192]; mp::encodeCore(p, core); hex(core, 192); printf(" "); hex(eb.data(), eb.size()); printf("\n"); ev.clear(); }
  }
}
