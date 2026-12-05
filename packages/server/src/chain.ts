// One ChainLink per network we anchor to. Deployments come from the CHAINS variable
// (the files in packages/contracts/deployments/). Transactions from one wallet go one at a time.
import { createPublicClient, createWalletClient, http, parseEventLogs, type Hex } from 'viem';
import { privateKeyToAccount } from 'viem/accounts';
import { baseSepolia, sepolia, foundry } from 'viem/chains';
import REG from '../../contracts/artifacts/DeviceRegistry.json';
import ATT from '../../contracts/artifacts/AttestationRegistry.json';
import type { Env } from './config.ts';

export const REG_ABI = (REG as any).abi;
export const ATT_ABI = (ATT as any).abi;
const VIEM_CHAINS: Record<number, any> = { [baseSepolia.id]: baseSepolia, [sepolia.id]: sepolia, [foundry.id]: foundry };

export type Deployment = {
  network: string; chainId: number; rpc: string; publicRpc?: string; explorer: string | null;
  deviceRegistry: Hex; attestationRegistry: Hex; manufacturer: Hex; publisher: Hex;
  /** Only for the local anvil chain: its public test keys. */
  devKeys?: { deployer: Hex; publisher: Hex };
};

export function deployments(env: Env): Deployment[] {
  try { return env.CHAINS ? JSON.parse(env.CHAINS) : []; } catch { return []; }
}

export const publicInfo = (d: Deployment) => ({
  network: d.network, chain_id: d.chainId, rpc: d.publicRpc ?? d.rpc, explorer: d.explorer,
  device_registry: d.deviceRegistry, attestation_registry: d.attestationRegistry, manufacturer: d.manufacturer, publisher: d.publisher,
});

export class ChainLink {
  name: string;
  dep: Deployment;
  pc: any;
  mfr: any;
  pub: any;
  private queue: Promise<unknown> = Promise.resolve();

  constructor(dep: Deployment, key?: string) {
    this.name = dep.network;
    this.dep = dep;
    const chain = VIEM_CHAINS[dep.chainId];
    if (!chain) throw new Error(`unknown chain id ${dep.chainId}`);
    const transport = http(dep.rpc, { retryCount: 4, retryDelay: 400 }) // public RPCs drop requests now and then;
    this.pc = createPublicClient({ chain, transport, pollingInterval: 1000 });
    const mk = dep.devKeys?.deployer ?? key;
    const pk = dep.devKeys?.publisher ?? key;
    if (mk) this.mfr = createWalletClient({ account: privateKeyToAccount(mk as Hex), chain, transport });
    if (pk) this.pub = createWalletClient({ account: privateKeyToAccount(pk as Hex), chain, transport });
  }

  get chainId() { return this.dep.chainId; }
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

  rootIdOf(rc: any) {
    const logs = parseEventLogs({ abi: ATT_ABI, logs: rc.logs, eventName: 'RootPublished' }) as any[];
    return Number(logs[0].args.rootId);
  }

  async registerDevice(id: Hex, x: Hex, y: Hex, fw: Hex) {
    const [, , status] = await this.pc.readContract({ address: this.dep.deviceRegistry, abi: REG_ABI, functionName: 'deviceKey', args: [id] });
    if (Number(status) !== 0) return { tx: null, already: true };
    const tx = await this.send(this.mfr, this.dep.deviceRegistry, REG_ABI, 'register', [id, x, y, fw]);
    await this.wait(tx);
    return { tx, already: false };
  }

  /** Sends publishRoot; returns the tx hash right away and a promise of the root id. */
  async publishRoot(root: Hex, count: number, fromTs: number, toTs: number) {
    const tx = await this.send(this.pub, this.dep.attestationRegistry, ATT_ABI, 'publishRoot', [root, count, BigInt(fromTs), BigInt(toTs)]);
    return { tx, done: this.wait(tx).then((rc: any) => ({ rootId: this.rootIdOf(rc) })) };
  }

  /** For a root sent earlier: its id if the tx is mined, null if still pending. */
  async rootIdIfMined(tx: Hex) {
    const rc = await this.pc.getTransactionReceipt({ hash: tx }).catch(() => null);
    if (!rc) return null;
    if (rc.status !== 'success') throw new Error(`tx reverted ${tx}`);
    return this.rootIdOf(rc);
  }

  async recordSession(a: { sessionId: Hex; deviceId: Hex; head: Hex; fromSeq: number; toSeq: number; humanBps: number; ownerBps: number; pass: boolean }) {
    const tx = await this.send(this.pub, this.dep.attestationRegistry, ATT_ABI, 'recordSession',
      [a.sessionId, a.deviceId, a.head, BigInt(a.fromSeq), BigInt(a.toSeq), a.humanBps, a.ownerBps, a.pass]);
    return { tx, done: this.wait(tx) };
  }

  /** True once an exam result is on-chain under this key. */
  async sessionRecorded(key: Hex) {
    const r: any = await this.pc.readContract({ address: this.dep.attestationRegistry, abi: ATT_ABI, functionName: 'getSession', args: [key] });
    return Number(r.recordedAt) !== 0;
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

/** Clients for every configured chain. Without `withKeys` they can only read. */
export function openChains(env: Env, withKeys = false): ChainLink[] {
  const out: ChainLink[] = [];
  for (const d of deployments(env)) {
    try { out.push(new ChainLink(d, withKeys ? env.CHAIN_KEY : undefined)); } catch (e: any) { console.warn(`[chain] ${d.network} disabled: ${e.message}`); }
  }
  return out;
}
