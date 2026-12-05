# Blockchain and on-chain attestations for a hardware human-presence device (HackItAll 2026, status 5 December 2026)

Scope note: this file covers only the blockchain/attestation layer on top of the team's ESP32 + biometric sensors + random stimuli + secure-element device. Proof-of-personhood systems (World ID, Idena, Human Passport, Semaphore basics, Self, zkPassport, EUDI wallet) and the device's anti-replay protocol and sensor spoofs are already covered in `docs/Proof of humanity beyond CAPTCHA.md` and `research_notes/Proof of humanity beyond CAPTCHA/` (especially `personhood_identity_deepfakes.md` and `hardware_hackathon_sensors.md`) and are not repeated. Method limits: the session's shared web-search budget ran out after 12 searches, so most evidence below comes from direct fetches of official docs, EIPs, GitHub READMEs, datasheets and the EDPB PDF. ETHGlobal and Devpost project pages returned HTTP 403 to automated fetches, so hackathon precedents rely on search-result summaries and on the Devpost scrape already saved in `devpost_projects_raw.json` (412 projects). Claims that come only from search-result summaries are marked "(search summary)".

---

## 1. Where does blockchain add real value for a proof-of-humanity device, and where is it decoration that judges will see through?

### Takeaway
A chain adds real value only where several parties who do not trust each other (or the team's server) must check the same claim: a public registry of device keys with public revocation, a tamper-evident log the operator cannot rewrite, per-action nullifiers, and above all a smart contract that refuses to act without a fresh device signature. It cannot make the sensor honest, and the EU data-protection board (EDPB) explicitly asks controllers to justify why a blockchain is needed at all. "Encrypt the biometrics and put them on-chain" is the textbook decoration and is also legally discouraged. The pitch should replace "encryption" with signatures, commitments, nullifiers and zero-knowledge proofs.

### Cited Findings
**General "do you need a blockchain?" criteria**
- Wüst & Gervais ("Do you need a Blockchain?", IACR ePrint 2017/375, published at the 2018 Crypto Valley Conference) compare permissionless and permissioned chains with a central database and give a structured method to pick the right one. — [IACR ePrint 2017/375](https://eprint.iacr.org/2017/375)
- NIST IR 8202 warns that the "fear of missing out" leads organisations to ask "we want to use blockchain somewhere, where can we do that?". It lists the features that make a chain suitable:
  - many and distributed participants;
  - a "want or need for lack of trusted third party";
  - "a decentralized naming service or ordered registry";
  - "a need to reduce or eliminate manual efforts of reconciliation and dispute resolutions";
  - "full provenance … shared amongst participants".
  On the Wüst & Gervais flowchart, NIST notes that "most paths lead to 'no' with only a few leading to 'maybe'", and it adds that blockchains are "tamper evident and tamper resistant", not strictly immutable. — [NIST IR 8202](https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf)
- Bruce Schneier (2019) on trust:
  - "Blockchain doesn't eliminate the need to trust human institutions"; it shifts "some of the trust in people and institutions to trust in technology".
  - "Do you need a public blockchain? The answer is almost certainly no."
  - Whatever is entered into the ledger still has to be trusted; the ledger cannot check the truth of input data (the oracle problem).
  — [Schneier on Security](https://www.schneier.com/blog/archives/2019/02/blockchain_and_.html)

**The EDPB's necessity test**
- EDPB Guidelines 02/2025 v2.0 (adopted 7 July 2026), para 46, require controllers to answer four questions before using a blockchain:
  - "Will the data on the blockchain contain personal data?"
  - "If so, why is a blockchain necessary for this processing? (What is the rationale for this choice? What are the alternatives?)"
  - Which type of chain should be used ("Is a private blockchain sufficient? … Is a 'zero-knowledge' architecture possible?")
  - Which technical and organisational measures are used.
  Para 47 adds that the choice "has to comply with the necessity principle" and that "it is thus important to document why this has been chosen". — [EDPB Guidelines 02/2025 v2.0](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf)
- EDPB para 49: "Public blockchains should only be employed if public access to the blockchain is necessary for at least one of the purposes of the processing." Para 103: "the EDPB recommends looking at other tools if the strong integrity property of blockchains is not needed." — [EDPB v2.0](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf)

**How Vitalik Buterin frames what blockchains are for**
- In September 2026 he wrote that a modern network like post-upgrade Ethereum "is called a 'blockchain' to a large extent for historical reasons". The "cryptographic world computer" he describes is "an architecture that combines blockchains with cryptographic privacy and verification, and powerful decentralized off-chain components", in place of "a ledger onto which you can indiscriminately dump computation and data". — [Vitalik, "The cryptographic world computer"](https://vitalik.eth.limo/general/2026/09/27/the_cryptographic_world_computer.html)
- In September 2025 he argued that sensor- and hardware-heavy futures need "verifiability (including, ideally, directly by end users)". Hardware verification needs ways "of scanning chips to verify that they actually have the logic that they are supposed to have", including destructive random audits. He also proposes that surveillance equipment be "open source and verifiable" and subject to random public inspection. — [Vitalik, "The importance of full-stack openness and verifiability"](https://vitalik.eth.limo/general/2025/09/24/openness_and_verifiability.html)

**The investor view on proof of personhood (a16z)**
- Eddy Lazzarin: "Obtaining a unique ID is free for humans, but costly and difficult for AIs". He treats privacy-preserving uniqueness as "a non-negotiable property of any proof of personhood system". — [a16z crypto, Big Ideas 2025](https://a16zfrontier.com/posts/article/big-ideas-crypto-2025/)

**Cautionary cases from real networks**
- Helium HIP 149 (start date 2 June 2026, status "Approved") retires Proof-of-Coverage on both Mobile and IoT, because "Proof-of-Coverage pays for existing rather than for serving subscribers". Retirement is "preferable to maintaining a verifier code path that produces near-zero rewards". The document is internally inconsistent: it says PoC is "already retired by consensus", yet also says emissions stop at a later program upgrade. — [Helium HIP 149](https://raw.githubusercontent.com/helium/HIP/main/0149-helium-utility-and-emissions-realignment.md)
- Hivemapper deliberately does not trust a single device. Its verification is a hex-level "vision-based consensus" where "each Bee device's observations are cross-referenced with those from other devices", aimed at "AI-generated imagery, replay attacks, or other forms of manipulation". It is designed not to rely "solely on human validation or hardware level validation". — [Hivemapper docs](https://docs.hivemapper.com/honey-token/map-data-structure-and-verification/)
- Coinbase's on-chain "Verified Account" attestations (EAS on Base) reflect the account "as of the time of issuance", and later changes "may not be reflected immediately". Coinbase says they are "for informational purposes only". — [coinbase/verifications](https://github.com/coinbase/verifications)
- Regulators have attacked paying people for biometrics. Brazil's ANPD ordered World to stop token compensation for iris scans, with fines of BRL 50,000 per day (from earlier research). — [CoinGeek](https://coingeek.com/worldcoin-ordered-to-suspend-incentives-for-biometric-data/)

**Gaps on the agent and machine side**
- ERC-8004 "Trustless Agents" (draft, created 13 Aug 2025) gives AI agents an on-chain Identity Registry (ERC-721), a Reputation Registry and a Validation Registry. Its limits:
  - It has no concept of a human principal behind an agent; the "owner" is just a token holder.
  - It warns that Sybil attacks are possible.
  - If `supportedTrust` is empty, the ERC "is used only for discovery, not for trust".
  — [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004)
- World Chain markets "Priority Blockspace for Humans", which prioritises "anonymously verified human interactions over bots and AI". A gas allowance for verified humans is "coming soon". — [World Chain features](https://docs.world.org/world-chain/quick-start/features.md)

### Inferences
- **Value matrix to use on a slide (our judgement):**

  | Property | Real value when... | Decoration judges see through |
  |---|---|---|
  | Public verifiability | At least two independent relying parties (a website, a dapp, a robot, an agent wallet) check a presence claim without calling the team's server | Only the team's own app ever reads it |
  | Device key registry and revocation | Devices may be built or owned by different parties; anyone can see which keys and firmware hashes are valid and which were revoked | One team, one device, one server ("we could have used Postgres") |
  | Tamper-evident log | The operator could be tempted to rewrite history (exam attendance, poll turnout, audit trail). Anchor only Merkle roots | Writing every heartbeat or reading on-chain |
  | Nullifiers (Semaphore / World ID) | One person, one action per scope, unlinkable across scopes | Claimed by a liveness device that cannot know whether the same person came twice |
  | Programmable enforcement | A contract (for example an AI agent's wallet) refuses to move funds without a fresh device signature; there is no server to bribe or hack | An "NFT receipt" that no contract or site ever reads |
  | Expiring, revocable credential | Presence decays, so the claim must be re-checkable by others and expire within minutes | A permanent "I am human" soulbound token (the key can be sold, and the claim goes stale) |
  | Token incentives | Almost never at hackathon scale | "Earn tokens for being human", which invites farming (Helium) and runs into regulators who oppose paying for biometrics |
  | Encrypting biometrics on-chain | Never | Always (see section 6) |

- **The honest boundary line for the pitch:** the chain proves *which registered device key signed what, when, and whether that key is still trusted*. It does not prove that the sensor reading was true (Schneier's oracle problem). Physical spoofs, such as a signal generator on the electrodes or a hired human relay, still pass. Say this out loud; it reads as competence.
- **Liveness is not uniqueness.** A presence device proves "a living body responded just now", not "this is a new person". So any "one human, one vote" claim needs a separate uniqueness anchor (an event ticket, World ID, a zkPassport or Self proof, or a future EUDI pseudonym). Separating presence (the device) from uniqueness (the credential) from agency (the agent wallet) is the sharpest framing available. It extends the earlier report's "humanness ≠ identity ≠ agency" framing.
- **The answer to the team's literal question ("impress the jury using blockchain by encrypting").** Do not encrypt; *sign, commit and prove*. Signatures give authenticity, salted commitments hide data, nullifiers give unlinkable one-per-scope actions, and ZK proofs prove properties without revealing data. Encryption on a public, permanent ledger is the one thing the EDPB singles out as not solving the problem (section 6).

### Gaps
- No published hackathon judging rubric that explicitly penalises "blockchain for its own sake" was found (ETHGlobal judging pages were not fetchable). The criticism is sourced to NIST, Schneier, the EDPB and Wüst & Gervais rather than to hackathon judges.
- The full Wüst & Gervais flowchart PDF returned 403. It is described here only through NIST's summary of it.

---

## 2. How do DePIN networks register devices with secure elements and sign sensor data on-chain (IoTeX, peaq, Helium, DIMO, Hivemapper, GEODNET, Silencio, NATIX)?

### Takeaway
The mature DePIN pattern is the same everywhere: a key generated inside the device (secure element, TEE or flash) → the device's DID or public key registered on-chain and bound to an owner NFT → readings signed on the device → verification and aggregation off-chain, with only rewards, roots or proofs settled on-chain. The 2026 evidence also shows the pattern's limits. Helium retired its hardware-secured Proof-of-Coverage, and Hivemapper relies on cross-device consensus rather than on any single device's signature. A student team should copy the registry pattern (cheap and real) and the multi-device cross-check (original), and skip the tokenomics.

### Cited Findings
**IoTeX ioID** (blog post, 20 Nov 2024)
- At boot the device creates a DID and DID document. "The DID's private key is stored in the device's secure element or flash" and "is used to sign on-device any data/activity produced by the device".
- The owner registers through the IoTeX Hub: the DID document goes to IPFS, the DID goes to the registry contract, and "an ioID NFT (i.e., ERC-6551 NFT)" is minted to the owner. Activation needs an IOTX deposit.
- W3bstream "will receive this verified data from verified devices and run zero-knowledge proofs (ZKPs)" and "settle a 'proof of real world activity' to the blockchain".
— [IoTeX blog](https://iotex.io/blog/ioid-on-chain-device-identity-for-verifiable-depins/)
- The ioID specification suggests a small deposit per DID registration, and adding manufacturer ID and serial number to the registry to flag fake devices (search summary). — [ioID specification](https://docs.iotex.io:2087/depin-infra-modules-dim/ioid-depin-identities/ioid-specification)
- IoTeX's step-by-step tutorial targets the **ESP32** with the ioID-SDK and ESP-IDF:
  - the firmware calls `did_generate()`, runs an HTTPS server and signs an ioID registration message that a client submits to the registry contract;
  - once registered, the device signs data messages with its DID key;
  - the tutorial warns that "the demo firmware does not provide a valid HTTPS certificate".
  — [IoTeX ioID ESP32 tutorial](https://docs.iotex.io/blockchain/build/depin/ioid-step-by-step-tutorial/a-fully-decentralized-approach)

**peaq**
- peaqID is a "W3C DID for machines" of the form `did:peaq:<machine id as decimal>`, where the machine ID is `uint256(keccak256(abi.encode(machineType, credentialSubject)))`. "The NFT's token ID is the machine ID in the peaqID", and the DID document is stored in `MachineRegistry`. Machine profiles can be read without login through the MCR API. The page does not mention hardware attestation. — [peaq docs](https://docs.peaq.xyz/peaqos/concepts/peaqid)
- On 21 Aug 2026 World ID was integrated into peaqOS, so robots can request a World ID proof that they are dealing with a unique human without learning who it is. The demo was a medication-delivery robot:
  - the patient verifies before the order is accepted;
  - the pharmacist verifies before loading;
  - the recipient verifies again before the compartment unlocks.
  The article is a contributed piece. It notes that Orb verification "has drawn scrutiny and enforcement action from data protection regulators", and it does not explain how proofs are validated. — [The Next Web](https://thenextweb.com/news/world-id-peaqos-human-verification-robots-machines)

**Helium**
- Helium mandated the ECC608 secure element (HIP-19). Microchip sells a pre-provisioned "ECC608 Trust&GO for Helium" part (ECC608-TNGHNT). HIP 72 proposed a "Secure Concentrator Card" to replace the ECC608 requirement; its adoption is unconfirmed (search summary). — [Helium HIP 72](https://github.com/helium/HIP/blob/main/0072-secure-concentrators.md); [Avnet ECC608-TNGHNT](https://my.avnet.com/silica/products/new-products/npi/2023/microchip-ecc608-tnghnt/); [Helium security requirements](https://docs.helium.com/hotspot-makers/become-a-maker/security-requirements)
- HIP 149 (June 2026, approved) retires Proof-of-Coverage, as quoted in section 1. — [HIP 149](https://raw.githubusercontent.com/helium/HIP/main/0149-helium-utility-and-emissions-realignment.md)

**DIMO** (search summary)
- The AutoPi-based device reads CAN-bus signals and signs them "using the included Ethereum wallet" with secp256k1 ECDSA. Data is validated against device history and payload metadata.
- A secure element authenticates the data; the first 300 devices were held back until the correct secure element was available.
— [DIMO user privacy](https://docs.dimo.org/docs/security/user-privacy); [DIMO hardware update](https://dimo.org/news/dimo-hardware-update)

**Hivemapper**
- Cross-device consensus: new devices start with low trust, "passing visual challenges and aligning with other devices' detections". Devices on the same vehicle are de-duplicated. — [Hivemapper docs](https://docs.hivemapper.com/honey-token/map-data-structure-and-verification/)

**Hackathon-scale DePIN example: WattWitness** (Chromion Chainlink hackathon, June 2025)
- Hardware: an ESP32 reads a Shelly EM meter every 10 s, an ATECC608 signs each payload, and a Raspberry Pi stores the readings.
- Every 5 minutes Chainlink Functions pull pending readings, which are compacted into a Merkle tree in a logger contract on Avalanche Fuji.
- No prize is shown.
— [Devfolio WattWitness](https://devfolio.co/projects/wattwitness-edcf)

**Media provenance analogue: Starling Lab** (2022)
- Starling Lab's secure-enclave prototype signs a hash of media at capture inside protected hardware, creating a "tamper-evident record from the first millisecond of the asset's existence". Its partners were HTC and Numbers Protocol. — [Starling Lab](https://starling.stanford.edu/prototypes/secure-enclave-signing/)

### Inferences
- **Copy for the hackathon:** (1) a device key that never leaves the chip; (2) an on-chain registry entry {device public key, firmware hash, 72-bit chip serial, owner, revoked flag}; (3) signed readings verified off-chain; (4) only verdicts, roots or attestations on-chain. WattWitness shows the batching-into-Merkle-roots step is feasible in a hackathon.
- **Do not copy:** device NFTs, ERC-6551 accounts, deposits, token rewards or W3bstream-style ZK pipelines. Each adds an ecosystem dependency and no jury-visible value in 24 hours.
- **Make the Hivemapper lesson an originality hook:** "we do not trust one device either". Two presence devices that must co-sign the same random stimulus (architecture F in section 7) bring DePIN's cross-device consensus to humanity checks.
- **Make peaq + World ID the 2080 framing line:** machines already ask humans for proof of humanity (delivery robots, August 2026). The team's device is the *physical* end of that loop, proving a body is present rather than that an iris was once scanned.

### Gaps
- GEODNET, NATIX and Silencio device-attestation and anti-spoofing mechanisms were not found. Their docs landing pages describe only token rewards, and docs.silencio.network did not resolve. The search budget ran out before targeted queries could be made.
- DIMO's current hardware-audit page returned 404 after its redirect. DIMO's secure-element details come from older pages and a search summary.
- I could not confirm whether IoTeX's W3bstream is still the active verification layer in late 2026; the ioID blog is from November 2024.
- The peaq testnet ("agung") and peaq SDK names were not confirmed.

---

## 3. Which attestation layers and ZK tools are hackathon-ready (EAS, Sign Protocol, Verax, ERC-5192, W3C VC 2.0, World ID on-chain, Semaphore, circom/Noir/RISC Zero)?

### Takeaway
For a 24-hour build, the **Ethereum Attestation Service (EAS)** is the best fit. It is a built-in contract on Base and Optimism and their testnets. It has native expiry, revocation, references between attestations, delegated (gasless) attestations, cheap timestamping of off-chain data, and a Merkle-based selective-disclosure helper. A custom *resolver* contract can make an attestation impossible unless a registered device signed it. **Semaphore V4** (deployed on Base Sepolia) is the ready-made nullifier layer. World ID 4.0 verifies on-chain only on World Chain, while its 3.0 router has testnet deployments on Base, Optimism and World Chain. ERC-5192 soulbound tokens have no expiry or revocation and are the weakest choice. ERC-8004 is the natural hook for "AI agents must declare themselves".

### Cited Findings
**EAS**
- EAS and its SchemaRegistry are OP Stack predeploys at `0x4200000000000000000000000000000000000021` (EAS) and `0x4200000000000000000000000000000000000020` (SchemaRegistry), introduced in Bedrock. — [OP Stack predeploys spec](https://specs.optimism.io/protocol/predeploys.html)
- EAS deployments (MIT licence):

  | Network | Version | EAS address |
  |---|---|---|
  | Base Sepolia | 1.2.0 | predeploy |
  | Optimism Sepolia | 1.0.2 | predeploy |
  | Arbitrum Sepolia | 1.3.0 | `0x2521021fc8BF070473E1e1801D3c7B4aB701E1dE` |
  | Polygon Amoy | 1.3.0 | `0xb101275a60d8bfb14529C421899aD7CA1Ae5B5Fc` |
  | Sepolia | 0.26 | `0xC2679fBD37d54388Ce493F1DB75320D236e1815e` |

  It is also deployed on Base, Optimism, Arbitrum, Polygon, Linea, Scroll, Celo, Ink, Unichain, zkSync and others. World Chain is not listed. — [eas-contracts README](https://github.com/ethereum-attestation-service/eas-contracts)
- EAS SDK (`@ethereum-attestation-service/eas-sdk`) features:
  - `attest`, `multiAttest`, `revoke`;
  - `expirationTime` (0 means no expiry) and `refUID` links between attestations;
  - off-chain attestations (`signOffchainAttestation`, `verifyOffchainAttestationSignature`);
  - delegated attestations (`signDelegatedAttestation` / `attestByDelegation`, so one key signs and another pays gas);
  - `timestamp` / `multiTimestamp`, which anchor any 32-byte value on-chain;
  - `PrivateData`, which builds a salted Merkle tree so you can attest only the root and later reveal selected fields with `generateMultiProof`.
  — [EAS SDK README](https://cdn.jsdelivr.net/npm/@ethereum-attestation-service/eas-sdk@2.9.1/README.md)
- Base mainnet EAS explorer showed 3,644,502 attestations, 2,094 schemas and 2,595 unique attesters when fetched on 5 Dec 2026. — [base.easscan.org](https://base.easscan.org/)
- Precedent for a resolver plus a permitted attester: Coinbase issues "Verified Account", "Verified Country" and "Verified Coinbase One" EAS attestations on Base from a single attester. A Coinbase resolver restricts "schema usage to permitted attesters", and `AttestationVerifier.sol` / `AttestationAccessControl.sol` show how to gate functions on attestations. — [coinbase/verifications](https://github.com/coinbase/verifications)
- EAS is being standardised further: ERC-8176 (draft, 26 Feb 2026) defines EAS attestations over ERC-7730 clear-signing descriptors. Off-chain attestations are EIP-712-signed blobs, and schema UIDs derive from the schema string, resolver and revocable flag. — [ERC-8176](https://eips.ethereum.org/EIPS/eip-8176)

**Sign Protocol and Verax**
- Sign Protocol sits in the "SIGN Stack (Sovereign Infrastructure for Global Nations)", per Whitepaper revision 3.4.6 (November 2026). It is used "for facts that a ledger or smart contract must verify". The docs list EVM contracts (ISP, ISPHook), schema hooks, an NPM SDK, the SignScan REST/GraphQL API and a ZK-circuit tutorial. The pages for supported networks and data storage could not be read. — [Sign whitepaper/docs](https://docs.sign.global/whitepaper/)
- Verax is "a shared attestation registry for EVM chains". Issuers write through "portals" with reusable validation "modules", and there are "compatibility helpers for EAS-oriented ecosystems". It is permissionless on testnets, but on mainnets an issuer allowlist in `PortalRegistry` gates schema, module and portal registration. — [Verax docs](https://docs.ver.ax/)

**Soulbound tokens and verifiable credentials**
- ERC-5192 (Final) is a "minimal interface to make tokens soulbound": `locked(tokenId)`, `Locked` and `Unlocked` events, interface ID `0xb45a3c0e`. It defines no expiry and no revocation. — [ERC-5192](https://eips.ethereum.org/EIPS/eip-5192)
- W3C Verifiable Credentials Data Model v2.0: the press release is dated 15 May 2025. — [W3C press release](https://www.w3.org/press-releases/2025/verifiable-credentials-2-0/)

**Semaphore V4**
- Deployed on 7 testnets (Sepolia, Arbitrum Sepolia, Optimism Sepolia, Polygon Amoy, Base Sepolia, Linea Sepolia, Gnosis Chiado) and 7 mainnets. The Base Sepolia Semaphore contract is `0xC10E5102A2Cc077BE3B9740Fc0Ad7e27Ff8E0245`. — [Semaphore deployed contracts](https://docs.semaphore.pse.dev/deployed-contracts)
- `validateProof` "first checks whether a proof with the same nullifier has already been validated", verifies, saves the nullifier and emits an event. Groups use LeanIMT, a Poseidon incremental Merkle tree. — [Semaphore contracts reference](https://docs.semaphore.pse.dev/technical-reference/contracts)

**World ID on-chain**
- 3.0 (legacy) uses `WorldIDRouter.verifyProof` (Orb-only `groupId = 1`), with testnet routers on World Chain, Ethereum, Base and Optimism Sepolia.
- 4.0 uses `verify(...)` on `WorldIDVerifier`, deployed on World Chain (production `0x00000000009E00F9FE82CfeeBB4556686da094d7`, staging `0x703a6316c975DEabF30b637c155edD53e24657DB`), and as `WorldIDSatellite` on "other chains" (only Arc listed).
- The docs warn that the action must be reduced to a field element (`uint256(keccak256(bytes(action))) >> 8`) or the call reverts with `PublicInputNotInField`. The contract must store the nullifier to block reuse.
— [World ID on-chain verification](https://docs.world.org/world-id/idkit/onchain-verification.md)
- The World ID overview shows only backend verification in the quickstart ("verify proof + nullifier on your backend"). Its credentials are Proof of Human (Orb), Proof of Attributes (NFC document) and Proof of Presence (selfie liveness). — [World ID overview](https://docs.world.org/world-id/overview)

**ZK verification costs and verifiers**
- EIP-1108 sets bn254 precompile gas at ECADD 150, ECMUL 6,000 and pairing 34,000·k + 45,000. — [EIP-1108](https://eips.ethereum.org/EIPS/eip-1108)
- RISC Zero's `RiscZeroVerifierRouter` is deployed on 14 chains, including Base Sepolia, Ethereum Sepolia, Optimism Sepolia and Arbitrum Sepolia. — [RISC Zero verifier contracts](https://dev.risczero.com/api/blockchain-integration/contracts/verifier)

**Agent registries**
- ERC-8004 Identity Registry entries point to an agent registration file listing services (A2A, MCP, ENS, DID), `x402Support` and optional `supportedTrust` values ("reputation", "crypto-economic", "tee-attestation"). The Validation Registry accepts 0–100 scores from validators using "stake-secured inference re-execution, zkML verifiers or TEE oracles". — [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004)

### Inferences
- **Pick EAS over a soulbound NFT.** A presence claim must expire within minutes and be revocable if a device is compromised; ERC-5192 offers neither. An EAS attestation with `expirationTime = now + 10–15 min`, `revocable = true` and a resolver that checks the device signature on-chain is the most defensible "humanity receipt". Judges who know Web3 will see a "Human NFT" as 2022-era.
- **The resolver is the technical "wow".** Normally the team's backend key would be the attester, so a judge can ask "so I just trust your server?". With a resolver that verifies the ATECC608's P-256 signature through the `0x100` precompile (section 4) and checks the device registry, *only a registered, non-revoked physical device* can cause an attestation to exist. Anyone can pay the gas (delegated or relayed); no one can forge the content. This answers the "why blockchain?" question directly.
- **Gas estimates (our arithmetic, unmeasured):**
  - A snarkjs or Semaphore Groth16 verification needs at least 4 pairings, so about 181,000 gas for pairings alone (34,000×4 + 45,000), plus about 6,000 per public input for ECMUL, plus a nullifier SSTORE. Expect roughly 230k–330k gas per `validateProof`. On a testnet this is free; on Base mainnet at the 0.005 gwei floor it is a fraction of a cent of L2 execution plus the L1 data fee.
  - RISC Zero and Noir are overkill for 24 hours unless a team member already knows them.
- **Semaphore is the right nullifier layer for "one human, one vote/petition"** because it is already deployed on Base Sepolia. Group admission must, however, be gated by a uniqueness anchor plus the device's presence check (see the liveness-vs-uniqueness point in section 1).
- **World ID on-chain is possible but awkward on Base Sepolia.** 4.0 verifies natively only on World Chain; the 3.0 testnet router exists on Base Sepolia, but the Orb-only group and the staging simulator complicate a live demo. The earlier research also rated World ID gating as overdone at ETHGlobal and politically loaded in the EU. Use it at most as an optional "uniqueness anchor" plug-in.

### Gaps
- Sign Protocol's supported chains, hybrid Arweave/IPFS storage and ZK attestation details could not be verified (llms.txt 404; the docs root only redirects).
- The Solana Attestation Service docs (attest.solana.com redirects to solana.com/docs/tools/attestations) returned HTTP 429, so there is no feature summary.
- The Noir Solidity-verifier docs returned 404, so there are no gas figures for UltraHonk verifiers.
- No measured EAS gas figure for a multi-field schema with a resolver. Third-party figures conflict:
  - about 48–50k gas per attestation ([Attestix](https://attestix.pages.dev/docs/guides/base-l2-anchor), [SESHAT](https://seshat-docs.pages.dev/docs/attestations/));
  - "$3–15" or "$5–25" on Base in contradictory Chainscore tables ([Chainscore](https://www.chainscorelabs.com/comparisons/identity-soulbound-vs-verifiable-credentials/reputation-scoring-protocols/attestationstation-optimism-vs-eas));
  - one Etherscan EAS transaction that used 387,349 gas, of unknown type.

  Use `estimateGas` in the SDK.
- No V4-specific Semaphore gas benchmark was found.
- The Base Sepolia EAS explorer URL (expected at base-sepolia.easscan.org) was not verified.

---

## 4. Which chains/testnets fit, what does an attestation cost, how fast is integration, and does the secure element's curve match the chain (incl. MultiversX)?

### Takeaway
The deciding technical fact is the chip's curve. The ATECC608B supports **only NIST P-256 (secp256r1)**, while Ethereum accounts use secp256k1. EVM chains that ship the P-256 precompile at `0x100` (Base and Optimism via the OP Stack Fjord upgrade, Arbitrum via ArbOS 32, Ethereum L1 since Fusaka on 3 Dec 2025) can verify the chip's signature *inside a smart contract* for about 3,450–6,900 gas. Solana also has an activated secp256r1 program. MultiversX contracts expose Ed25519, secp256k1 and BLS verification but no P-256, so a MultiversX build must either drop the secure element or trust a backend. **Base Sepolia** is the best single choice: an EAS predeploy, Semaphore, a World ID 3.0 router, a RISC Zero router, the P-256 precompile and a 0.1 ETH/day faucet. MultiversX makes sense only if it is a HackItAll sponsor; we found no evidence that it is.

### Cited Findings
**Secure-element and ESP32 crypto**
- The ATECC608B datasheet lists:
  - "NIST Standard P256 (ECC secp256r1) Elliptic Curve Support" (the only curve listed);
  - "Protected storage for up to 16 keys";
  - "Two High-Endurance Monotonic Counters";
  - "Unique 72-Bit Serial Number".
  A host "can verify a signature of the serial number to prove that the serial number is authentic and not a copy". — [Microchip ATECC608B summary datasheet](https://ww1.microchip.com/downloads/aemDocuments/documents/SCBU/ProductDocuments/DataSheets/ATECC608B-CryptoAuthentication-Device-Summary-Data-Sheet-DS40002239B.pdf)
- Espressif's `atecc608_ecdsa` example lists targets ESP32, -C2, -C3, -C6, -H2, -P4 and -S3. — [Espressif component registry](https://components.espressif.com/components/espressif/esp-cryptoauthlib/examples/atecc608_ecdsa)
- Several newer Espressif chips (ESP32-H2, -H21, -C5, -P4, per ESP-IDF docs) have an on-chip ECDSA peripheral. The P-256 key sits in an eFuse block that is "completely inaccessible (default mode) for any resources outside the cryptographic modules" (search summary). This is an alternative if no ATECC608 is available. — [ESP-IDF ECDSA, ESP32-H2](https://docs.espressif.com/projects/esp-idf/en/v6.1/esp32h2/api-reference/peripherals/ecdsa.html); [ESP32-P4](https://docs.espressif.com/projects/esp-idf/en/stable/esp32p4/api-reference/peripherals/ecdsa.html); [ESP32-C5](https://docs.espressif.com/projects/esp-idf/en/v6.1/esp32c5/api-reference/peripherals/ecdsa.html)

**P-256 support by chain**
- EIP-7951 (Final) introduces "`P256VERIFY` a precompile at the address `0x100`" with "a gas cost of `6900` gas". It "maintains full interface compatibility with RIP-7212 implementations deployed on Layer 2 networks" (RIP-7212 costs 3,450 gas). It also fixes a missing point-at-infinity check in RIP-7212, which L2s should patch. The precompile takes a 160-byte input (hash, r, s, x, y) and returns 32 bytes (partly search summary). — [EIP-7951](https://eips.ethereum.org/EIPS/eip-7951); [RIP-7212](https://github.com/ethereum/RIPs/blob/master/RIPS/rip-7212.md)
- Fusaka activated on Ethereum mainnet on 3 Dec 2025 at 21:49:11 UTC (epoch 411392) and includes EIP-7951. — [Ethereum Foundation blog](https://blog.ethereum.org/2025/11/06/fusaka-mainnet-announcement)
- The OP Stack Fjord upgrade (Base and Optimism) includes "RIP-7212: Precompile for secp256r1 Curve Support". — [OP Fjord spec](https://specs.optimism.io/protocol/fjord/overview.html)
- Arbitrum ArbOS 32 "Bianca" adds RIP-7212. — [Arbitrum docs](https://docs.arbitrum.io/run-arbitrum-node/arbos-releases/arbos30)
- Polygon PoS activated RIP-7212 in its Napoli hard fork (search summary of a forum post). — [Ethereum Magicians](https://ethereum-magicians.org/t/eip-7212-precompiled-for-secp256r1-curve-support/14789?page=7)
- Solana SIMD-0075 has status "Activated", with program `Secp256r1SigVerify1111111111111111111111111`. Its motivation is to "leverage the secure element of users' existing mobile devices". A pure-sBPF verification would have cost about 42M compute units. — [SIMD-0075](https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0075-precompile-for-secp256r1-sigverify.md)

**Base fees and faucets**
- The fee is the L2 execution fee plus the L1 security fee ("typically the L1 security fee is higher"). The mainnet minimum base fee is 0.005 gwei (since the Jovian upgrade), so 200,000 gas costs about $0.002 of L2 execution at ETH $2,000, excluding the L1 fee. — [Base network fees](https://docs.base.org/base-chain/network-information/network-fees)
- Base Sepolia faucets: Coinbase Developer Platform gives "up to 0.1 ETH per 24 hours" (also callable from the CDP SDK); thirdweb, Alchemy, QuickNode, Chainstack and ethfaucet.com also offer faucets. — [Base faucets](https://docs.base.org/base-chain/tools/network-faucets)
- l2fees.info on 5 Dec 2026 (undated "continuously updated" data; Base not listed):

  | Network | Send ETH | Swap tokens |
  |---|---|---|
  | Optimism | $0.09 | $0.18 |
  | Arbitrum One | $0.09 | $0.27 |
  | zkSync Era | $0.07 | not listed |
  | Starknet | $0.19 | $0.57 |
  | Ethereum L1 | $1.10 | $5.48 |

  — [l2fees.info](https://l2fees.info/)

**World Chain**
- Fees combine L2 execution and an L1 security fee. Its human features (Priority Blockspace for Humans, a World ID-gated paymaster idea, a gas allowance "coming soon") are in section 1. — [World Chain fees](https://docs.world.org/world-chain/developers/fees.md); [World Chain features](https://docs.world.org/world-chain/quick-start/features.md)

**MultiversX**
- "MultiversX uses the Ed25519 algorithm to sign transactions." — [MultiversX signing docs](https://docs.multiversx.com/developers/signing-transactions/signing-transactions.md)
- The smart-contract Crypto API offers `verify_ed25519_legacy_managed`, `verify_bls`, `verify_secp256k1` and `verify_custom_secp256k1`. No secp256r1 or P-256 function is listed. — [MultiversX SC API functions](https://docs.multiversx.com/developers/developer-reference/sc-api-functions.md)
- Fees follow `erd_min_gas_limit + erd_gas_per_data_byte × len(data)` times the gas price, plus contract execution at a price modifier. The docs give no numeric example. — [MultiversX gas and fees](https://docs.multiversx.com/developers/gas-and-fees/overview)
- The docs index lists relayed v3 (gasless) transactions, native auth, sdk-js and sdk-py, and Rust smart-contract tutorials (not read in full). — [MultiversX relayed transactions](https://docs.multiversx.com/developers/relayed-transactions.md); [sdk-js](https://docs.multiversx.com/sdk-and-tools/sdk-js/sdk-js.md)
- Bucharest presence:
  - "Blockchain Day @ UPB | Powered by MultiversX & Binance" on 9 Dec 2025 at Politehnica University of Bucharest. — [MultiversX events](https://multiversx.com/events/multiversx)
  - Partner of the April 2024 Bucharest Hackathon at the Odeon Theatre (search summary). — [Nasdaq press release](https://www.nasdaq.com/press-release/over-200-passionate-programmers-participated-in-the-bucharest-hackathon-2024-and-the)
  - The xDay 2023 hackathon's in-person finale was in Bucharest (search summary). — [MultiversX blog](https://multiversx.com/blog/xday-hackathon-2023-announcement)
- MultiversX's hackathons page lists only online or non-Romanian 2024–2026 events: Build Wars (13 Jan 2026, $50k+ Supernova track), AI MegaWave (Mar 2025, up to $150k), Proof of Hack (2024), and Milton Friedman University (Budapest, 2024). It shows no upcoming event. The grants programme is "Growth Games". — [MultiversX hackathons](https://multiversx.com/events/hackathons)

**Other chains with only partial data**
- Polygon Amoy hosts EAS 1.3.0 and Semaphore. — [eas-contracts](https://github.com/ethereum-attestation-service/eas-contracts); [Semaphore deployments](https://docs.semaphore.pse.dev/deployed-contracts)
- Starknet sends cost about $0.19 on l2fees. — [l2fees.info](https://l2fees.info/)

### Inferences
- **Recommended stack (build-time estimates are ours):**
  - Base Sepolia;
  - Foundry for contracts (`forge create`, about 1 h to a first deployed contract for someone who has used it before);
  - viem in a Next.js or Node backend and dashboard;
  - `@ethereum-attestation-service/eas-sdk` for attestations;
  - `@semaphore-protocol/*` for the poll;
  - CDP faucet funds.
  A team new to Solidity should budget 3–4 h for the registry, resolver and vault contracts, plus 2–3 h for dashboard wiring.
- **Curve-to-chain decision table:**

  | Signing key | Chains where a contract can verify it natively | Consequence |
  |---|---|---|
  | ATECC608 P-256 key (tamper-resistant) | Base, Optimism, Arbitrum, Polygon PoS (RIP-7212); Ethereum L1 since Fusaka; Solana (secp256r1 program) | Verify the device directly in the contract; the strongest story |
  | ESP32 software secp256k1 key in (encrypted) flash | Every EVM chain via `ecrecover`; MultiversX `verify_secp256k1` | Easiest wallet integration, but the key is extractable from flash; DIMO uses secp256k1 in its device wallet |
  | ESP32 software Ed25519 key | MultiversX (`verify_ed25519_legacy_managed`); Solana (ed25519 program) | MultiversX-native, but no secure element protects the key |
  | ATECC608 P-256 key, verified by the team's backend, which then posts | Any chain | Re-introduces the trusted server; judges will spot it |

- **How to implement the P-256 check (sketch, not tested):**
  - The ESP32 computes `digest = SHA-256(payload)`, and the ATECC608 signs the digest (raw 64-byte r‖s).
  - The contract recomputes `sha256(abi.encodePacked(...))` with the SHA-256 precompile and calls `address(0x100).staticcall(abi.encodePacked(digest, r, s, x, y))`, accepting only a 32-byte return equal to 1.
  - On a chain without the precompile the call returns empty and must be treated as failure.
  - Include the ATECC608 monotonic counter and a contract-issued nonce in the payload, and require `counter > lastCounter[device]`. P-256 signatures are malleable ((r, s) and (r, n−s) are both valid), so the signature itself must never be used as a unique ID.
- **MultiversX verdict:** pursue it only if HackItAll 2026 has a MultiversX prize track, or if a judge comes from MultiversX. The honest version then signs with an Ed25519 key in ESP32 flash (with flash encryption and secure boot) and openly says that it gives up the secure element. Do not pretend the ATECC608 is in the trust path when a backend re-signs for it.
- **World Chain is a strong narrative but a risky build:** "the chain that gives humans priority over bots". For a hardware demo, Base Sepolia is safer.

### Gaps
- I could not confirm whether HackItAll 2026 has MultiversX (or any chain) as a sponsor: hackitall.ro and hackitall.lsacbucuresti.ro did not resolve. The earlier research found that the December 2025 edition centred on Stripe agentic commerce.
- Not verified in this pass:
  - that MultiversX was founded in Romania (the brief says so);
  - that RIP-7212 is active specifically on Base Sepolia and Polygon Amoy (inferred from Fjord and Napoli applying to those networks);
  - whether ESP32-S3 and ESP32-C6 have the eFuse ECDSA peripheral (not in the docs found);
  - integration time for thirdweb;
  - Sui fees and attestation tooling;
  - MultiversX's concrete devnet fee numbers.
- No source gives the dollar cost of a Base mainnet EAS attestation including the L1 data fee in December 2026.

---

## 5. What have hackathon projects combining hardware, blockchain and identity/liveness done, what did judges reward, and how is blockchain-in-hackathons criticised?

### Takeaway
Blockchain is common in human-verification hackathon projects but rarely decisive. In the team's own Devpost scrape of 412 humanity, CAPTCHA and deepfake projects, 41 mention a chain or ZK and 9 won anything. The winners were mostly sponsor tracks ("[MLH] Best Use of Solana") or identity-specialist hackathons, and none was a general-hackathon grand prize won *because of* the chain. Several near-identical ideas won nothing: a "liveness verifier for DePIN" on Solana, soulbound plus zk-SNARK humanity tokens, an Algorand "60-second proof-of-personhood token", and "deepfake evidence locked on the blockchain". The open space is *hardware-rooted, contract-enforced* checks. Agent-spending co-signers exist (Cosign with EEG, HUMANLOCK), but we found none that enforces a secure-element signature on-chain.

### Cited Findings
**Devpost scrape statistics** (412 projects collected for the earlier research; analysed in this pass)
- 61 of the 412 projects won any prize (14.8%). 41 mention blockchain, ZK, World ID, Solana or similar, and 9 of those 41 won a prize (22%). — [devpost_projects_raw.json, local file built from Devpost searches](https://devpost.com/software/search?query=captcha)

**Prize-winning projects with a chain or ZK component**

| Project | Hackathon | Prize | What it did |
|---|---|---|---|
| [Can't HackHer](https://devpost.com/software/can-t-hackher) | HackHERS 2026 | "[MLH] Best Use of Solana" | Deepfake-fraud defence app |
| [ReelTrust](https://devpost.com/software/reeltrust) | HackLondon 2026 | "[MLH] Best Use of Presage" | Presage vital-sign SDK plus "Solana to authenticate" videos |
| [Catphish](https://devpost.com/software/catphish-vw0qsi) | Hack_NCState 2026 | "Siren's Call First Place" (track) | Voice biometrics plus comprehension test; Solana in its stack |
| [Anonyome Labs PHC project](https://devpost.com/software/test-7gtomq) | Decentralized Identity Foundation Hackathon 2024 | Anonyome Labs 1st Place | Personhood credentials with VC, DID and ZKP (circom) |
| [Sybil-proof identity](https://devpost.com/software/web3-mkdgh6) | Supernova 2022 | Public Good 2nd | Sybil-proof identity using decentralised AI human detection |
| [V-Ident](https://devpost.com/software/v-ident-real-time-identity-verification-mobile-application-19kdg7) | Frostbyte | "Participation & Completion Recognition" only | rPPG pulse plus snarkjs ZK proofs, "zero biometrics stored" |

**Near-identical ideas that won nothing**

| Project | Hackathon | What it did |
|---|---|---|
| [KineticPay](https://devpost.com/software/kineticpay) | AI ATL 2025 | "AI-powered liveness verifier for DePIN, using Gemini to validate human motion and Solana to incentivize it" |
| [Authbound](https://devpost.com/software/authbound) | Chainlink Spring 2023 | Soulbound tokens plus ZK-SNARKs |
| [BoltID](https://devpost.com/software/boltid) | 2025 | Algorand 60-second PoP token |
| [HumanProof](https://devpost.com/software/humanproof) | Midnight Hackathon 2026 | ZK, "CAPTCHA is dead" |
| [ZIP](https://devpost.com/software/zip-zero-exposure-identity-proof) | Midnight Hackathon 2026 | ZK humanity proof |
| [TrustChain](https://devpost.com/software/team-zero1) | Sinhgad 2026 | Deepfake proof "on the blockchain" |
| [BlinkTrap](https://devpost.com/software/swarm-brn7hc) | HackEurope 2026 | Economic friction on Solana devnet |

**Closest precedents to agent-spending gates (none on-chain enforced)**
- [Cosign](https://devpost.com/software/cosign-d7cr4x) (Oct 2026): "uses EEG to prove a live human looked at the order before an agent spends big".
- [HUMANLOCK](https://devpost.com/software/humanlock) (Sep 2026): "the vault neither human nor agent can open alone".
- [Karuna](https://devpost.com/software/karuna-f89n2c) (University Blockchain Conference Hackathon 2026): "binding agents to boundaries set by humanity", built on Arc/Circle.
- The scrape shows no prize for any of the three.

**ETHGlobal hardware entries** (search summaries only; pages returned 403)
- [BananaMesh](https://ethglobal.com/showcase/bananamesh-bpn7n) (ETHGlobal Lisbon 2026): won a World prize ("Selfie Check Beta" 1st place); its node runs on an ESP32-S3, with no secure element mentioned.
- [Quantum Safe](https://ethglobal.com/showcase/quantum-safe-ca44q) (Buenos Aires): won Ledger's Creativity Award on an STM32; secure-element integration was "explicitly out of scope".
- [ADMOJO](https://ethglobal.com/showcase/admojo-shhh0) (Taipei): ESP32 tap verification with "ECDSA-secured firmware"; no prize shown.
- [Testament](https://ethglobal.com/showcase/testament-79f0t) (iPhone TEE) and [ChainSpeed](https://ethglobal.com/showcase/chainspeed-mmv50) (iOS Secure Enclave): hardware attestation from phones.
- [LensMint Camera](https://ethglobal.com/showcase/lensmint-camera-yzu6m), [IRL Oracle Protocol](https://ethglobal.com/showcase/irl-oracle-protocol-k7z9b) and [Realcast](https://ethglobal.com/showcase/realcast-5t5oo): surfaced by the search, but their details could not be retrieved.

**From the earlier report**
- World ID gating is "default at ETHGlobal", and "Proof-of-Human" won 1st at ETHGlobal NY 2026. — [ETHGlobal Proof-of-Human](https://ethglobal.com/showcase/proof-of-human-1cg2d); [World Guard](https://ethglobal.com/showcase/world-guard-j2t54)

**Critiques**
- See section 1: NIST IR 8202 on FOMO-driven adoption and flowcharts where most paths lead to "no", and Schneier's "almost certainly no". — [NIST IR 8202](https://nvlpubs.nist.gov/nistpubs/ir/2018/NIST.IR.8202.pdf); [Schneier](https://www.schneier.com/blog/archives/2019/02/blockchain_and_.html)

### Inferences
- **What judges at a general (non-crypto) hackathon such as HackItAll are likely to reward:** a chain that does a job nothing else does, shown live in under 30 seconds. Examples are a reverted transaction, a revoked device, or a double vote rejected on-chain. "We stored a hash on Solana" scored nothing in the scrape outside sponsor tracks.
- **The winning justification pattern:** name the *other party* who must verify without trusting you, such as a dapp, a robot, an auditor or an AI agent's wallet, and show that party verifying live. If no such party exists, cut the chain.
- **The hackathon's previous theme points to the right story.** HackItAll's December 2025 edition centred on Stripe agentic commerce (earlier research), so a presence-gated *agent wallet* speaks directly to what the organisers care about.
- **Be ready for two jury questions:**
  - "Why not a database?" Answer: public verifiability by third parties plus contract-enforced policy; cite EDPB para 49's "necessary for at least one of the purposes".
  - "Can't a human just sit there for the bot?" Answer: yes. Show the attack ladder and say what the chain *does not* prove.

### Gaps
- No judges' written comments on hardware-plus-blockchain identity projects were found (ETHGlobal and Devpost pages are blocked from automated fetches).
- The Devpost scrape was built for CAPTCHA, Turing and deepfake queries, so it under-samples crypto-native hackathons. The 22% vs 14.8% prize-rate comparison is indicative only.
- Prize details for WattWitness, LensMint, IRL Oracle Protocol and Realcast are unknown.

---

## 6. Encryption and privacy on-chain: what do the GDPR and the EDPB Guidelines 02/2025 v2.0 (July 2026) allow, and how should the team design for it?

### Takeaway
The EDPB's final blockchain guidelines (v2.0, adopted 7 July 2026) are blunt:
- Personal data should not be stored on a blockchain, not even encrypted or hashed, if erasure must remain possible.
- Encrypted data stays personal data and its protection "will be overtaken by time".
- Salted or keyed hashes are still personal data, and unsalted hashes are insufficient.
- The preferred pattern is a "proof of existence" (pointer, keyed hash or perfectly hiding commitment) with the real data off-chain, and a DPIA for anything high-risk.
- Wallet addresses can themselves be personal data.

So the device must keep raw biometrics on the device (or delete them after scoring), and only device-level facts, verdict bits and salted session commitments should ever touch the chain.

### Cited Findings
All findings in this section are from [EDPB Guidelines 02/2025 v2.0](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf) unless another source is given.

**Adoption and consultation**
- The title page reads "Adopted on 07 July 2026" (version 2.0, after public consultation). Version 1.1 was adopted on 8 April 2025.
- An EDPB consultation report covers feedback on whether public keys and wallet addresses are personal data, and on erasure versus immutability (search summary). — [EDPB consultation report](https://www.edpb.europa.eu/system/files/2026-07/edpbreport_publicconsultaton_guidelines_blockchain_202502_en.pdf)

**What counts as personal data on a chain**
- Para 26: an account identifier is "a public key derived from a private key known to the user". "If the user is a natural person and those public keys can be used to identify the individuals by means reasonably likely to be used … then those identifiers qualify as personal data."
- Footnote 12: on-chain metadata such as "transaction identifiers, wallet addresses, event logs, receipts, state transitions" can also contain personal data.
- Para 48: "In general, it is not advisable to store personal data on the blockchain, and it should not be stored in the content of transactions."
- Para 49 (Art. 25(2)): personal data must not by default be accessible "to an indefinite number of natural persons"; public chains only if "public access … is necessary for at least one of the purposes".

**Encryption, hashing and commitments**
- Para 51: "encrypted personal data is still personal data and encryption does not remove the need for GDPR compliance. Further, even state-of-the-art encryption perfectly implemented will be overtaken by time if the blockchain is retained indefinitely."
- Para 52 on salted or keyed hashes:
  - "the hash will also be considered personal data";
  - after deleting the key or salt, "the hash should not be linkable to the original data, provided that the algorithm has not been broken, the keys have not been compromised or leaked, and the salt was not leaked or poorly chosen";
  - "unsalted or unkeyed hashes should, in general, not be considered sufficient".
- Para 53: with a commitment "computed using a perfectly hiding state-of-the art scheme, then once the original data and its witness are deleted, the commitment persisting in the blockchain is useless".
- Para 54: if personal data must go on-chain, store only "a proof of existence (e.g. by use of a pointer, a cryptographic commitment or a hash generated from a keyed hash function, etc.)", with the verification data off-chain "ensuring a high level of confidentiality".
- Para 56: "Privacy-Enhancing Technologies such as zero-knowledge proofs … can be helpful", but they "should be carefully tested, validated" and paired with other measures.

**Erasure, legal basis and risk assessment**
- Para 70: Art. 9 data needs an Art. 9(2) exception.
- Para 71: consent must be "freely given, specific, informed and unambiguous".
- Para 91: a DPIA is mandatory where processing is likely high-risk. Para 96 (in the DPIA section): encryption systems "have an undetermined, but limited, lifespan".
- Para 102: "The rights to erasure and to object must be complied with by design."
- Para 104: "It is technically demanding and often difficult to grant the request for rectification or for erasure … when clear text, encrypted or hashed data is recorded on a blockchain. It is therefore not advisable to register personal data in those forms on a blockchain."
- The EDPB footnotes the Spanish regulator's technical note "Proof of concept Blockchain and the right of erasure". — [AEPD tech note](https://www.aepd.es/guias/Tech-note-blockchain.pdf)

**Earlier research and the regulatory record on biometrics**
- Deciding a *category* (human or not) without uniquely identifying anyone falls outside Art. 9, if templates are deleted and an alternative is offered. Romania's Law 190/2018 requires explicit consent for automated decisions based on biometric or health data (see `Proof of humanity beyond CAPTCHA.md`). — [EDPB 3/2019](https://edpb.europa.eu/sites/edpb/files/consultation/edpb_guidelines_201903_videosurveillance.pdf)
- Colombia's regulator held that "encryption and fragmentation do not make iris data anonymous" when it upheld its shutdown order against World (from earlier research). — [Provimarcas summary of SIC](https://provimarcas.com/en/the-sic-confirms-the-immediate-and-permanent-shutdown-of-the-sensitive-data-processing-operation-carried-out-by-world-foundation-and-tools-for-humanity-corporation-in-colombian-territory/)

### Inferences
- **Data placement for the device (design rule set):**

  | Data | Where it lives | Why |
  |---|---|---|
  | Raw PPG, GSR, ECG, pupil or breath streams | Never leave the ESP32 RAM; discarded after feature extraction | Minimisation; special-category risk |
  | Extracted features (latencies, response-present flags) | Signed payload sent to the verifier; not stored, or stored off-chain with a TTL | Needed to compute the verdict only |
  | Verdict (HUMAN / INCONCLUSIVE / LIKELY-BOT), timestamp bucket, device ID, counter | On-chain, inside the attestation or event | Device-level fact, not data about an identifiable person |
  | Session commitment `keccak256(sessionId ‖ 32-byte random salt)` | On-chain; salt only in the user's QR or phone | Para 52 compliant; user-held erasure, since deleting the salt unlinks it |
  | User wallet address | Avoid; use `recipient = 0x0`, or a fresh per-session address shown as a QR | Para 26: addresses can be personal data |
  | Device public key, firmware hash, serial | On-chain registry | Device data; publishing it is the purpose (public verifiability) |

- **Commitment nuance for a sharp technical answer:** hash commitments (keccak or Poseidon with a random salt) are only *computationally* hiding. Para 53's strongest form, "perfectly hiding", points to Pedersen-style commitments. For a hackathon, a 256-bit random salt held only by the user plus "delete the salt = unlinkable" (para 52) is the defensible claim. Say "computationally hiding".
- **IPFS or Arweave do not solve erasure.** By the same logic as paras 51 and 104, an encrypted biometric blob on any storage you cannot delete is still personal data and will eventually be decryptable. Never upload sensor recordings anywhere permanent. (Arweave's permanence and IPFS pinning behaviour were not re-verified in this pass.)
- **Put the para 46 answers on one slide:**
  1. Is there personal data on-chain? No biometrics; only device facts and salted commitments.
  2. Why a blockchain? So third parties and contracts can verify device-rooted presence without trusting our server, and so revocation is public.
  3. Which type? A public L2 testnet, because public verifiability *is* the purpose (para 49); private-chain alternatives considered.
  4. Which measures? On-device processing, commitments, no addresses, expiry, consent screen, non-biometric fallback, plus a one-paragraph DPIA.

  This mirrors the EDPB's own questions, so a legally literate judge will recognise it.

### Gaps
- The EDPB consultation report and the AEPD technical note were not read in full.
- No EU regulator decision applying Guidelines 02/2025 v2.0 to an on-chain proof-of-personhood or liveness system was found.

---

## 7. Which 5–8 architectures should the team build, ranked by jury impact versus risk, and what is each one's "wow moment"?

### Takeaway
Build **B (Presence Receipt with a device-registry resolver)** as the foundation and **A (an AI-agent wallet that cannot spend without a fresh human-presence signature)** as the stage moment. Both run on Base Sepolia with EAS plus the P-256 precompile, and they share 80% of the code. Add **E (Merkle-anchored session log)** for free. If time remains, add **C (Semaphore "one human, one vote" poll)** for audience participation. The other ideas are either riskier (two-device co-presence), crowded (content provenance) or ecosystem bets (IoTeX, peaq, MultiversX) that make sense only for a sponsor prize.

### Cited Findings
These are the facts each architecture relies on (details in sections 1–6).
- The P-256 precompile at `0x100` costs 3,450 gas on L2s (RIP-7212) and 6,900 gas on L1 (EIP-7951), and is live on OP Stack chains (Fjord), Arbitrum (ArbOS 32) and Ethereum L1 (Fusaka, 3 Dec 2025). — [EIP-7951](https://eips.ethereum.org/EIPS/eip-7951); [OP Fjord](https://specs.optimism.io/protocol/fjord/overview.html); [Arbitrum ArbOS 32](https://docs.arbitrum.io/run-arbitrum-node/arbos-releases/arbos30); [Fusaka](https://blog.ethereum.org/2025/11/06/fusaka-mainnet-announcement)
- The ATECC608B gives P-256 keys, monotonic counters and a unique 72-bit serial. — [ATECC608B datasheet](https://ww1.microchip.com/downloads/aemDocuments/documents/SCBU/ProductDocuments/DataSheets/ATECC608B-CryptoAuthentication-Device-Summary-Data-Sheet-DS40002239B.pdf)
- EAS on Base Sepolia is a predeploy. Its SDK supports expiry, revocation, `refUID`, delegated attestations, timestamping and `PrivateData` Merkle disclosure. — [OP predeploys](https://specs.optimism.io/protocol/predeploys.html); [EAS SDK](https://cdn.jsdelivr.net/npm/@ethereum-attestation-service/eas-sdk@2.9.1/README.md)
- Coinbase shows the "permitted attester via resolver" pattern on Base. — [coinbase/verifications](https://github.com/coinbase/verifications)
- Semaphore V4 is deployed on Base Sepolia at `0xC10E5102A2Cc077BE3B9740Fc0Ad7e27Ff8E0245`, and `validateProof` stores nullifiers. — [Semaphore deployments](https://docs.semaphore.pse.dev/deployed-contracts); [Semaphore contracts](https://docs.semaphore.pse.dev/technical-reference/contracts)
- ERC-8004 agent registries lack any human-principal concept. — [ERC-8004](https://eips.ethereum.org/EIPS/eip-8004)
- WattWitness shows ESP32 + ATECC608 readings batched into on-chain Merkle roots in a hackathon. — [Devfolio WattWitness](https://devfolio.co/projects/wattwitness-edcf)
- Hivemapper's cross-device consensus targets "AI-generated imagery, replay attacks". — [Hivemapper](https://docs.hivemapper.com/honey-token/map-data-structure-and-verification/)
- World ID was integrated into peaqOS so robots can verify humans (Aug 2026). — [The Next Web](https://thenextweb.com/news/world-id-peaqos-human-verification-robots-machines)
- Cosign (EEG co-signing agent purchases) and HUMANLOCK are the closest hackathon precedents; neither shows on-chain enforcement or a prize. — [Cosign](https://devpost.com/software/cosign-d7cr4x); [HUMANLOCK](https://devpost.com/software/humanlock)
- EDPB paras 49, 52–54 and 104 set the privacy constraints. — [EDPB v2.0](https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf)

### Inferences
All architectures, scores and build times below are our proposals and estimates. Build times are *on top of* a working device that already outputs a signed verdict, for a team with one person comfortable in Solidity and TypeScript.

**Ranking (jury impact vs risk)**

| Rank | Architecture | Jury impact (1–5) | Risk | Extra build | Best rubric criteria it lifts |
|---|---|---|---|---|---|
| 1 | **A. "Mâna pe buton" ("Hand on the button"): presence-gated AI-agent vault** | 5 | Medium | 8–12 h (4–6 h if B exists) | Theme, Impact, Pitch |
| 2 | **B. Presence Receipt: EAS attestation whose resolver verifies the device's P-256 signature against an on-chain device registry, with expiry and revocation** | 4 | Low | 6–10 h | Prototype, Impact |
| 3 | **C. "Un om, un vot" ("One person, one vote"): Semaphore poll gated by presence plus a uniqueness anchor** | 4 | Medium | 8–12 h | Theme, Pitch (audience) |
| 4 | **D. Agent Registry + Human Sponsor (ERC-8004-style)** | 4 | Low–Medium | 8–10 h | Impact, Originality |
| 5 | **F. "Strângere de mână" ("Handshake"): two-device co-presence proof** | 4 | High | 12–18 h (needs 2 devices) | Originality, Pitch |
| 6 | **E. Tamper-evident session log (Merkle roots via EAS `timestamp`)** | 3 | Very low | 3–5 h | Prototype (credibility add-on) |
| 7 | **G. "Made by a present human" content anchor** | 3 | Medium | 8–12 h | Theme |
| 8 | **H. Ecosystem variants (IoTeX ioID / peaq / MultiversX)** | 2–3 (unless sponsor) | High | 10–16 h | Sponsor prize only |

**A. "Mâna pe buton" ("Hand on the button"): a presence-gated AI-agent vault**
- **On-chain:** an `AgentVault` contract on Base Sepolia holds test USDC or ETH and is controlled by an LLM agent's key.
  - Below a limit the agent can spend freely.
  - Above it, or to unlisted addresses, `execute()` requires a payload signed by a *registered, non-revoked* presence device: `SHA-256(chainId ‖ vault ‖ actionHash ‖ deviceId ‖ counter ‖ nonce ‖ verdict ‖ expiry)`. The contract verifies it with `staticcall` to `0x100`, checks `verdict == HUMAN`, `expiry > block.timestamp` and `counter > lastCounter[deviceId]`, then executes.
  - Optionally it also requires a valid Presence Receipt (B) via `refUID`.
- **Off-chain:** the agent (any LLM with a wallet tool) proposes the transaction. The dashboard shows the pending action's hash as a QR code or on an OLED next to the device. The device runs the random-stimulus liveness test and, only on HUMAN, makes the ATECC608 sign a payload bound to *that* action hash.
- **Privacy:** nothing biometric leaves the device. On-chain there are only a device ID, a counter, a verdict and the action hash, with no user address.
- **Chain and libraries:** Base Sepolia; Foundry; viem; ESP-IDF esp-cryptoauthlib. No ERC-4337 is needed; a plain contract is enough (a Safe module or Coinbase Smart Wallet passkey route is a stretch goal).
- **Wow moment:**
  1. The agent tries to "buy" something expensive, and the transaction **reverts live on BaseScan** with "HUMAN PRESENCE REQUIRED".
  2. Attack ladder: the agent fabricates the device JSON and the transaction reverts (bad signature); a replayed old signature reverts (counter or nonce).
  3. A volunteer puts a hand on the sensors, lights flash at random, the LED turns green, and the transaction lands in about 2 s.
  4. Close with: "There is no server to hack. The rule lives in the contract; the key lives in the chip."
- **Why it scores:** it is the only design where removing the chain removes the guarantee (enforcement without a trusted server). It maps onto agentic payments (AP2, x402, World AgentKit from the earlier research) and onto HackItAll's 2025 agentic-commerce theme. It also beats Cosign or HUMANLOCK by moving the check from a web server into a contract.
- **Risk:** P-256 encoding (raw r‖s, digest agreement between ESP32 SHA-256 and Solidity `sha256`, public key x/y extraction). Test it in Foundry with a vector produced by the real chip in the first 2 hours.

**B. Presence Receipt with a device-registry resolver**
- **On-chain:**
  - A `DeviceRegistry` holds {P-256 pubkey x/y, ATECC608 serial, firmware hash, owner, revoked}.
  - An EAS schema, for example `bytes32 sessionCommitment, bytes32 deviceId, uint8 verdict, uint32 counter, uint64 issuedAt, bytes deviceSig`, with `expirationTime = now + 15 min`, `revocable = true` and `recipient = 0x0`, or a fresh address.
  - A `PresenceResolver` (an EAS SchemaResolver) runs `onAttest` → registry lookup → P-256 verify → counter check, so the attestation *cannot exist* unless a real device signed it.
  - `revokeDevice()` makes all of that device's receipts fail a `isValidPresence(uid)` view.
- **Off-chain:** a backend relays (pays gas) using the EAS SDK. A tiny "relying party" demo site gates a comment box on `isValidPresence`.
- **Privacy:** the session commitment uses a salt that lives only in the QR code given to the user; deleting it unlinks the receipt (EDPB para 52). No biometrics are stored.
- **Wow moment:** the receipt appears on the EAS explorer in real time. Then "this device was stolen": revoke it on stage, and the relying site immediately rejects receipts from it. After 15 minutes, receipts expire on their own.
- **Why it scores:** it answers "why not a database?" with third-party verification plus public revocation, and it is low-risk.

**C. "Un om, un vot" ("One person, one vote"): a presence-gated Semaphore poll**
- **On-chain:** a Semaphore group on Base Sepolia, where only the booth's registrar contract may call `addMember`, after it sees a valid Presence Receipt *and* a uniqueness anchor. For the demo, the anchor is a one-time event ticket code; optionally a World ID 3.0 staging proof. A poll contract calls `validateProof` with `scope = pollId`.
- **Off-chain:** a Semaphore identity is generated in the voter's phone browser (`@semaphore-protocol/identity`, `/proof`), and a live tally dashboard runs alongside.
- **Privacy:** votes are unlinkable to people or devices; nullifiers prevent double votes per poll.
- **Wow moment:** the audience votes "Is the AI on stage human?". An AI agent with no presence-issued membership cannot vote. A teammate's second vote is rejected on-chain ("nullifier already used").
- **Theme hook:** Romania's annulled 2024 election and its roughly 25,000 coordinated accounts (earlier research).
- **Risk and honesty:** the device proves presence, not uniqueness, so say that the ticket or credential provides uniqueness. "Blockchain voting" is a cliché, so frame it as a petition or poll, never as elections.

**D. Agent Registry + Human Sponsor**
- **On-chain:**
  - An ERC-8004-style Identity Registry (ERC-721) where AI agents declare themselves (name, operator, endpoints, `supportedTrust`).
  - A `HumanSponsorship` EAS attestation, linked by `refUID` to a fresh Presence Receipt, binds a present human to an agent for 24 h.
  - Sites query `isSponsored(agentId)`.
- **Off-chain:** the "three doors" gateway from the earlier report (human / bad bot / declared agent), reading the registry.
- **Wow moment:** an undeclared bot is blocked. A declared agent gets in but must show a sponsor. When the sponsor's device is revoked, the agent is locked out.
- **Why it scores:** it fills ERC-8004's stated gap (no human principal, Sybil-prone) and matches the EU AI Act Art. 50 disclosure narrative. It is less visual than A.

**E. Tamper-evident session log** (add-on to any of the above)
- Every N minutes the backend builds a Merkle tree of all device-signed session records (verdict, device, counter, commitment) and anchors the root with EAS `timestamp` or one attestation, following WattWitness's pattern. Users get an inclusion proof in their QR code.
- **Wow moment:** edit one record in the database, and the dashboard shows the root mismatch in red.
- This is cheap credibility for "audit-grade" uses (exam halls, bank-branch step-ups).

**F. "Strângere de mână" ("Handshake"): two-device co-presence proof**
- Two registered devices receive the same contract-issued nonce. A shared stimulus (one flash or sound burst seen by both) must produce a response on *both* bodies inside the window, and both devices sign. The contract accepts a `CoPresence` event only with two valid P-256 signatures from distinct devices and timestamps within a few seconds.
- **Use cases:** in-person vouching, "pseudonym party" style, and a 2080 "human handshake" credential.
- This is DePIN cross-device consensus (Hivemapper) applied to humans.
- **Wow moment:** two volunteers clasp hands across the two devices, and the on-chain handshake appears.
- **Risk:** it needs two working devices and clock alignment, so it suits only a hardware-strong team.

**G. "Made by a present human" content anchor**
- During a presence session the user draws or writes something. The content hash plus the Presence Receipt UID are attested (or embedded as a reference in a C2PA manifest).
- **Wow moment:** a live sketch gets a "made while a human was present" badge; an AI-generated image has none.
- **Weakness:** presence proves a body was there, not that the body made the content (an AI could generate while a human sits). The deepfake/provenance-on-chain space is also crowded (TrustChain, HerJustice-lock, Aegis in the scrape). Use it only as a feature.

**H. Ecosystem variants**
- **IoTeX ioID:** register the ESP32 via ioID-SDK (official ESP32 tutorial) and mint a device NFT.
- **peaq:** a machine DID plus the World ID robot story.
- **MultiversX:** Ed25519 device key in flash, contract `verify_ed25519_legacy_managed`, relayed v3 for gasless; local Bucharest angle.
- Worth it only for a sponsor prize, because each adds deposits, new tooling and (for MultiversX) loses the secure element from the trust path.

**What to say on stage about "encryption"**
- "We encrypt nothing on-chain, on purpose. Your body stays in the device. The chain only holds the device's signed promise, a salted commitment you can make meaningless by deleting one QR code, and a rule that no AI can bypass." This line answers the team's original question, matches EDPB paras 51–54 and 104, and turns a likely judge objection into a point in the team's favour.

**Suggested 24-hour split for the recommended A + B + E**
- Hours 0–2: export the device public key; produce one real signature test vector; Foundry test with the `0x100` precompile (fork Base Sepolia).
- Hours 2–8: `DeviceRegistry`, `PresenceResolver` and EAS schema registration; relayer script in viem.
- Hours 8–14: `AgentVault`, plus an LLM agent with a wallet tool that tries to spend.
- Hours 14–18: dashboard (live receipts, revocations, vault events) and the Merkle-root job.
- Hours 18–24: attack-ladder rehearsal, the EDPB "para 46" slide, and fallback video recording.

### Gaps
- None of the architectures has been prototyped. Gas figures are arithmetic estimates.
- The ATECC608 signature-format details (DER vs raw, which digest command) should be confirmed against the esp-cryptoauthlib API on the real chip; this pass did not read that API.
- Whether a Safe module or Coinbase Smart Wallet can directly accept a P-256 device signer on Base Sepolia (as passkeys are) was not researched. It would make architecture A more "real-world" but is not needed for the demo.
- The HackItAll 2026 sponsor list, and therefore whether any chain-specific prize exists, is unknown.
