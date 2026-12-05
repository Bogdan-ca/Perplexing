// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {P256} from "@openzeppelin/contracts/utils/cryptography/P256.sol";
import {MerkleProof} from "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";
import {DeviceRegistry} from "./DeviceRegistry.sol";

/// @title PERPLEX attestation registry
/// @notice 1. The verifier anchors a Merkle root of band-signed pages every ~1 min, so nobody
///            (including us) can rewrite a page later.
///         2. Anyone can check a single page fully on-chain: it is in an anchored root, its band
///            is genuine, and the band's P-256 signature is valid.
///         3. At the end of an exam the verifier records the session result (hashes and ratios only).
///         No biometric data ever comes here: a page holds counters and scores, never raw signals.
contract AttestationRegistry {
    uint256 public constant CORE_LEN = 192;
    uint8 public constant CORE_VER = 1;

    // PageCore offsets (big-endian), see packages/schema/README.md
    uint256 private constant OFF_DEVICE = 1;
    uint256 private constant OFF_SEQ = 33;
    uint256 private constant OFF_HUMAN = 167;
    uint256 private constant OFF_OWNER = 168;

    enum Check {
        Ok,
        BadLength,
        BadVersion,
        UnknownRoot,
        NotInRoot,
        UnknownDevice,
        DeviceRevoked,
        BadSignature,
        LowHuman
    }

    struct Root {
        bytes32 root;
        uint32 count;
        uint64 fromTs;
        uint64 toTs;
        uint64 publishedAt;
    }

    struct SessionRecord {
        bytes32 deviceId;
        bytes32 head;
        uint64 fromSeq;
        uint64 toSeq;
        uint16 humanBps;
        uint16 ownerBps;
        bool pass;
        uint64 recordedAt;
    }

    DeviceRegistry public immutable registry;
    address public admin;
    address public publisher;
    Root[] private _roots; // rootId = index + 1
    mapping(bytes32 => SessionRecord) private _sessions;

    event RootPublished(uint256 indexed rootId, bytes32 root, uint32 count, uint64 fromTs, uint64 toTs);
    event PageVerified(
        uint256 indexed rootId, bytes32 indexed deviceId, uint64 seq, uint8 human, uint8 owner, bytes32 digest, address by
    );
    event SessionRecorded(
        bytes32 indexed sessionId,
        bytes32 indexed deviceId,
        bytes32 head,
        uint64 fromSeq,
        uint64 toSeq,
        uint16 humanBps,
        uint16 ownerBps,
        bool pass
    );
    event PublisherChanged(address indexed previous, address indexed next);

    error NotPublisher();
    error NotAdmin();
    error PageInvalid(Check reason);
    error SessionExists();

    constructor(DeviceRegistry registry_, address publisher_) {
        registry = registry_;
        admin = msg.sender;
        publisher = publisher_;
        emit PublisherChanged(address(0), publisher_);
    }

    modifier onlyPublisher() {
        if (msg.sender != publisher) revert NotPublisher();
        _;
    }

    function setPublisher(address next) external {
        if (msg.sender != admin) revert NotAdmin();
        emit PublisherChanged(publisher, next);
        publisher = next;
    }

    // ---------------------------------------------------------------- anchoring

    function publishRoot(bytes32 root, uint32 count, uint64 fromTs, uint64 toTs)
        external
        onlyPublisher
        returns (uint256 rootId)
    {
        _roots.push(Root(root, count, fromTs, toTs, uint64(block.timestamp)));
        rootId = _roots.length;
        emit RootPublished(rootId, root, count, fromTs, toTs);
    }

    function rootCount() external view returns (uint256) {
        return _roots.length;
    }

    function getRoot(uint256 rootId) external view returns (Root memory) {
        return _roots[rootId - 1];
    }

    // ---------------------------------------------------------------- page checks

    /// @notice digest = sha256(PageCore). The band signs exactly this (ECDSA P-256, low s).
    function pageDigest(bytes calldata core) public pure returns (bytes32) {
        return sha256(core);
    }

    /// @notice Merkle leaf = keccak256(digest). Inner nodes: keccak256 of the sorted pair (OpenZeppelin).
    function leafOf(bytes32 digest) public pure returns (bytes32) {
        return keccak256(abi.encodePacked(digest));
    }

    /// @notice Every check, in order. Returns the first one that fails (or Ok).
    function checkPage(
        bytes calldata core,
        bytes32 r,
        bytes32 s,
        bytes32[] calldata proof,
        uint256 rootId,
        uint8 minHuman
    ) public view returns (Check) {
        if (core.length != CORE_LEN) return Check.BadLength;
        if (uint8(core[0]) != CORE_VER) return Check.BadVersion;
        if (rootId == 0 || rootId > _roots.length) return Check.UnknownRoot;
        Root storage rt = _roots[rootId - 1];
        bytes32 digest = sha256(core);
        if (!MerkleProof.verifyCalldata(proof, rt.root, leafOf(digest))) return Check.NotInRoot;
        Check k = _checkSigner(core, digest, r, s, rt.publishedAt);
        if (k != Check.Ok) return k;
        if (uint8(core[OFF_HUMAN]) < minHuman) return Check.LowHuman;
        return Check.Ok;
    }

    function verifyPage(
        bytes calldata core,
        bytes32 r,
        bytes32 s,
        bytes32[] calldata proof,
        uint256 rootId,
        uint8 minHuman
    ) external view returns (bool) {
        return checkPage(core, r, s, proof, rootId, minHuman) == Check.Ok;
    }

    /// @notice The same checks, but leaves a public trace (an event) when the page is valid.
    function attestPage(
        bytes calldata core,
        bytes32 r,
        bytes32 s,
        bytes32[] calldata proof,
        uint256 rootId,
        uint8 minHuman
    ) external {
        Check k = checkPage(core, r, s, proof, rootId, minHuman);
        if (k != Check.Ok) revert PageInvalid(k);
        emit PageVerified(
            rootId,
            bytes32(core[OFF_DEVICE:OFF_DEVICE + 32]),
            uint64(bytes8(core[OFF_SEQ:OFF_SEQ + 8])),
            uint8(core[OFF_HUMAN]),
            uint8(core[OFF_OWNER]),
            sha256(core),
            msg.sender
        );
    }

    /// @dev A page is trusted if its band is active, or if the band was revoked only after the
    ///      page's root was anchored (the key was still good when the page was sealed).
    function _checkSigner(bytes calldata core, bytes32 digest, bytes32 r, bytes32 s, uint64 anchoredAt)
        private
        view
        returns (Check)
    {
        (bytes32 x, bytes32 y, uint8 status, uint64 revokedAt) =
            registry.deviceKey(bytes32(core[OFF_DEVICE:OFF_DEVICE + 32]));
        if (status == uint8(DeviceRegistry.Status.None)) return Check.UnknownDevice;
        if (status == uint8(DeviceRegistry.Status.Revoked) && revokedAt <= anchoredAt) return Check.DeviceRevoked;
        if (!P256.verify(digest, r, s, x, y)) return Check.BadSignature;
        return Check.Ok;
    }

    // ---------------------------------------------------------------- exam sessions

    /// @notice The result of one exam session: which band, the head of its page chain, the page
    ///         range, the HUMAN and OWNER ratios (basis points) and pass/fail. Written once.
    function recordSession(
        bytes32 sessionId,
        bytes32 deviceId,
        bytes32 head,
        uint64 fromSeq,
        uint64 toSeq,
        uint16 humanBps,
        uint16 ownerBps,
        bool pass
    ) external onlyPublisher {
        if (_sessions[sessionId].recordedAt != 0) revert SessionExists();
        _sessions[sessionId] =
            SessionRecord(deviceId, head, fromSeq, toSeq, humanBps, ownerBps, pass, uint64(block.timestamp));
        emit SessionRecorded(sessionId, deviceId, head, fromSeq, toSeq, humanBps, ownerBps, pass);
    }

    function getSession(bytes32 sessionId) external view returns (SessionRecord memory) {
        return _sessions[sessionId];
    }
}
