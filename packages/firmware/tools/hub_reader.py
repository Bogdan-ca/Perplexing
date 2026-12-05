"""Read PERPLEX hub frames (v2, 162 bytes) from a serial port, check them and save them.

Works on both paths, the frames are identical:
  - hub on USB:          python hub_reader.py COM7
  - via Core2 (USB):     python hub_reader.py COM11 --baud 921600

Writes one CSV row per sample (1 kHz): seq, t_us, piezo1..4, fsr, pulse, flex, and the IMU on the first
sample of each frame (accel in mg, gyro in 0.1 deg/s). --raw also keeps the raw byte stream.
Prints once a second: frames/s, CRC errors, seq gaps, and the min/max of each analog channel.
Needs: pip install pyserial
"""
import argparse
import struct
import sys
import time

import serial

FRAME = 162
SYNC = b'\xA5\x5A'
NCH, NS = 7, 10
FMT = '<2sHI' + 'H' * (NCH * NS) + 'h' * 6 + 'H'
assert struct.calcsize(FMT) == FRAME
NAMES = ['piezo1', 'piezo2', 'piezo3', 'piezo4', 'fsr', 'pulse', 'flex']


def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) if c & 0x8000 else (c << 1)
            c &= 0xFFFF
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('port')
    ap.add_argument('--baud', type=int, default=921600)
    ap.add_argument('--out', default=time.strftime('hub_%Y%m%d_%H%M%S.csv'))
    ap.add_argument('--raw', help='also save the raw byte stream to this file')
    a = ap.parse_args()

    ser = serial.Serial(a.port, a.baud, timeout=0.1)
    ser.dtr = True   # the hub only sends on USB while the port is open (DTR set)
    out = open(a.out, 'w', newline='')
    out.write('seq,t_us,' + ','.join(NAMES) + ',ax_mg,ay_mg,az_mg,gx_ddps,gy_ddps,gz_ddps\n')
    raw = open(a.raw, 'wb') if a.raw else None

    buf = bytearray()
    last_seq = None
    stats = dict(frames=0, crc=0, gaps=0)
    mins, maxs = [4095] * NCH, [0] * NCH
    t_show = time.time()
    print(f'reading {a.port} -> {a.out}  (Ctrl+C to stop)')
    try:
        while True:
            chunk = ser.read(4096)
            if raw and chunk:
                raw.write(chunk)
            buf += chunk
            while True:
                i = buf.find(SYNC)
                if i < 0:
                    del buf[:-1]
                    break
                if len(buf) - i < FRAME:
                    del buf[:i]
                    break
                f = bytes(buf[i:i + FRAME])
                v = struct.unpack(FMT, f)
                if crc16(f[2:160]) != v[-1]:
                    stats['crc'] += 1
                    del buf[:i + 1]          # false sync or corrupt frame: search again
                    continue
                del buf[:i + FRAME]
                seq, t0 = v[1], v[2]
                an = v[3:3 + NCH * NS]
                imu = v[3 + NCH * NS:3 + NCH * NS + 6]
                if last_seq is not None and seq != (last_seq + 1) & 0xFFFF:
                    stats['gaps'] += 1
                last_seq = seq
                stats['frames'] += 1
                for s in range(NS):
                    row = an[s * NCH:(s + 1) * NCH]
                    for c in range(NCH):
                        mins[c] = min(mins[c], row[c])
                        maxs[c] = max(maxs[c], row[c])
                    imu_txt = ','.join(map(str, imu)) if s == 0 else ',,,,,'
                    out.write(f'{seq},{(t0 + s * 1000) & 0xFFFFFFFF},' + ','.join(map(str, row)) + ',' + imu_txt + '\n')
            if time.time() - t_show >= 1.0:
                rng = '  '.join(f'{n}:{lo}-{hi}' for n, lo, hi in zip(NAMES, mins, maxs) if hi > 0)
                print(f"{stats['frames']:4d} frames/s (want 100)  crc_err {stats['crc']}  gaps {stats['gaps']}  {rng}")
                sys.stdout.flush()
                stats = dict(frames=0, crc=0, gaps=0)
                mins, maxs = [4095] * NCH, [0] * NCH
                t_show = time.time()
    except KeyboardInterrupt:
        pass
    finally:
        out.close()
        if raw:
            raw.close()
        print('saved', a.out)


if __name__ == '__main__':
    main()
