// One ChainLink per network we anchor to. Transactions from one wallet are sent one at a time.
import { readFileSync, existsSync } from 'node:fs';
import { createPublicClient, createWalletClient, http, parseEventLogs, type Hex } from 'viem';
import { privateKeyToAccount } from 'viem/accounts';
import { NETWORKS } from '../../contracts/networks.mjs';

const art = (n: string) => JSON.parse(readFileSync(new URL(`../../contracts/artifacts/${n}.json`, import.meta.url), 'utf8'));
export const REG_ABI = art('DeviceRegistry').abi;
export const ATT_ABI = art('AttestationRegistry').abi;

export type Deployment = {
  network: string; chainId: number; rpc: string; explorer: string | null;
  deviceRegistry: Hex; attestationRegistry: Hex; manufacturer: Hex; publisher: Hex;
};

export class ChainLink {
  name: string;
  dep: Deployment;
  pc: any;
  mfr: any;
  pub: any;
  private queue: Promise<unknown> = Promise.resolve();

  constructor(name: string) {
    const net = (NETWORKS as any)[name];
    if (!net) throw new Error(`unknown network ${name}`);
    const file = new URL(`../../contracts/deployments/${name}.json`, import.meta.url);
    if (!existsSync(file)) throw new Error(`no deployment for ${name}: run "npm run deploy:${name}" first`);
    this.name = name;
    this.dep = JSON.parse(readFileSync(file, 'utf8'));
    const rpc = process.env[net.rpcEnv] ?? net.rpc;
    const transport = http(rpc, { retryCount: 4, retryDelay: 400 }) // public RPCs drop requests now and then;
    this.pc = createPublicClient({ chain: net.chain, transport, pollingInterval: 1000 });
    // the local chain always uses anvil's public test keys; real chains use the keys from .env
    const mk = net.devKeys ? net.devKeys.deployer : process.env.MANUFACTURER_KEY ?? process.env.DEPLOYER_KEY;
    const pk = net.devKeys ? net.devKeys.publisher : process.env.PUBLISHER_KEY ?? mk;
    if (mk) this.mfr = createWalletClient({ account: privateKeyToAccount(mk), chain: net.chain, transport });
    if (pk) this.pub = createWalletClient({ account: privateKeyToAccount(pk), chain: net.chain, transport });
    const same = (a?: string, b?: string) => !!a && !!b && a.toLowerCase() === b.toLowerCase();
    if (!same(this.mfr?.account.address, this.dep.manufacturer)) console.warn(`[chain] ${name}: this key is not the registry's manufacturer (${this.dep.manufacturer}); registering bands will fail`);
    if (!same(this.pub?.account.address, this.dep.publisher)) console.warn(`[chain] ${name}: this key is not the publisher (${this.dep.publisher}); anchoring will fail`);
  }

  get chainId() { return this.dep.chainId; }
  /** What a browser needs to ask the chain itself. */
  get publicInfo() {
    return { network: this.name, chain_id: this.dep.chainId, rpc: this.dep.rpc, explorer: this.dep.explorer,
      device_registry: this.dep.deviceRegistry, attestation_registry: this.dep.attestationRegistry,
      manufacturer: this.dep.manufacturer, publisher: this.dep.publisher };
  }
  txUrl(tx?: string | null) { return tx && this.dep.explorer ? `${this.dep.explorer}/tx/${tx}` : null; }

  private serial<T>(fn: () => Promise<T>): Promise<T> {
    const p = this.queue.then(fn, fn);
    this.queue = p.catch(() => {});
    return p;
  }

  private async send(wallet: any, address: Hex, abi: any, functionName: string, args: unknown[]) {
    if (!wallet) throw new Error(`${this.name}: no key for ${functionName}`);
    return this.serial(async () => {
      const { request } = await this.pc.simulateContract({ account: wallet.account, address, abi, functionName, args });
      const hash: Hex = await wallet.writeContract(request);
      return hash;
    });
  }

  async wait(hash: Hex) {
    const rc = await this.pc.waitForTransactionReceipt({ hash, timeout: 90_000 });
    if (rc.status !== 'success') throw new Error(`tx reverted ${hash}`);
    return rc;
  }

  async registerDevice(id: Hex, x: Hex, y: Hex, fw: Hex) {
    const [, , status] = await this.pc.readContract({ address: this.dep.deviceRegistry, abi: REG_ABI, functionName: 'deviceKey', args: [id] });
    if (Number(status) !== 0) return { tx: null, already: true };
    const tx = await this.send(this.mfr, this.dep.deviceRegistry, REG_ABI, 'register', [id, x, y, fw]);
    await this.wait(tx);
    return { tx, already: false };
  }

  async deviceStatus(id: Hex): Promise<number> {
    const [, , status] = await this.pc.readContract({ address: this.dep.deviceRegistry, abi: REG_ABI, functionName: 'deviceKey', args: [id] });
    return Number(status);
  }

  /** Sends publishRoot; returns the tx hash right away and a promise of the root id. */
  async publishRoot(root: Hex, count: number, fromTs: number, toTs: number) {
    const tx = await this.send(this.pub, this.dep.attestationRegistry, ATT_ABI, 'publishRoot', [root, count, BigInt(fromTs), BigInt(toTs)]);
    const done = this.wait(tx).then((rc: any) => {
      const logs = parseEventLogs({ abi: ATT_ABI, logs: rc.logs, eventName: 'RootPublished' }) as any[];
      return { rootId: Number(logs[0].args.rootId), block: Number(rc.blockNumber) };
    });
    return { tx, done };
  }

  async recordSession(a: { sessionId: Hex; deviceId: Hex; head: Hex; fromSeq: number; toSeq: number; humanBps: number; ownerBps: number; pass: boolean }) {
    const tx = await this.send(this.pub, this.dep.attestationRegistry, ATT_ABI, 'recordSession',
      [a.sessionId, a.deviceId, a.head, BigInt(a.fromSeq), BigInt(a.toSeq), a.humanBps, a.ownerBps, a.pass]);
    return { tx, done: this.wait(tx) };
  }

  async checkPage(core: Hex, r: Hex, s: Hex, proof: Hex[], rootId: number, minHuman = 0): Promise<number> {
    return Number(await this.pc.readContract({ address: this.dep.attestationRegistry, abi: ATT_ABI, functionName: 'checkPage', args: [core, r, s, proof, BigInt(rootId), minHuman] }));
  }

  async attestPage(core: Hex, r: Hex, s: Hex, proof: Hex[], rootId: number, minHuman = 0) {
    const tx = await this.send(this.pub, this.dep.attestationRegistry, ATT_ABI, 'attestPage', [core, r, s, proof, BigInt(rootId), minHuman]);
    await this.wait(tx);
    return tx;
  }
}

export function openChains(names: string[]): ChainLink[] {
  const out: ChainLink[] = [];
  for (const n of names) {
    try {
      out.push(new ChainLink(n));
    } catch (e: any) {
      console.warn(`[chain] ${n} disabled: ${e.message}`);
    }
  }
  return out;
}
