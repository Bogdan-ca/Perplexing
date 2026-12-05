// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
import {DeviceRegistry} from "../src/DeviceRegistry.sol";
import {AttestationRegistry} from "../src/AttestationRegistry.sol";

contract PerplexTest is Test {
    uint256 constant N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551;

    DeviceRegistry reg;
    AttestationRegistry att;
    address mfr = address(0xA11CE);
    address pub = address(0xB0B);

    uint256 constant DEV_PK = 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef;
    uint256 constant OTHER_PK = 0xfedcba0987654321fedcba0987654321fedcba0987654321fedcba0987654321;
    bytes32 devX;
    bytes32 devY;
    bytes32 devId;

    function setUp() public {
        reg = new DeviceRegistry(mfr);
        att = new AttestationRegistry(reg, pub);
        (uint256 x, uint256 y) = vm.publicKeyP256(DEV_PK);
        devX = bytes32(x);
        devY = bytes32(y);
        devId = keccak256(abi.encodePacked(devX, devY));
        vm.prank(mfr);
        reg.register(devId, devX, devY, bytes32("fw-test"));
    }

    // ------------------------------------------------------------ helpers

    function _core(bytes32 id, uint64 seq, uint8 human) internal pure returns (bytes memory c) {
        c = abi.encodePacked(
            uint8(1), // ver
            id,
            seq,
            uint64(1_765_000_000_000 + seq * 1000), // t0 ms
            uint64(1_765_000_001_000 + seq * 1000), // t1 ms
            int64(0), // utc_off
            bytes16(keccak256(abi.encode("nonce", seq))),
            bytes32(keccak256(abi.encode("prev", seq))),
            bytes32(keccak256(abi.encode("events", seq)))
        );
        c = abi.encodePacked(
            c,
            uint16(10),
            uint16(9),
            uint16(0), // n_ev, n_bound, n_inj
            uint16(6),
            uint16(5),
            uint16(2),
            uint16(2),
            uint16(2),
            uint16(2),
            uint16(0),
            uint16(0) // by_kind
        );
        c = abi.encodePacked(c, human, uint8(0), uint8(0x0f), bytes4("SIM0"), bytes18(0));
        assertEq(c.length, 192);
    }

    function _sign(uint256 pk, bytes32 digest) internal pure returns (bytes32 r, bytes32 s) {
        (r, s) = vm.signP256(pk, digest);
        if (uint256(s) > N / 2) s = bytes32(N - uint256(s)); // low s, as on-chain verification requires
    }

    function _hashPair(bytes32 a, bytes32 b) internal pure returns (bytes32) {
        return a < b ? keccak256(abi.encodePacked(a, b)) : keccak256(abi.encodePacked(b, a));
    }

    /// Three pages, tree: root = H(H(L0, L1), L2). Returns the cores and the root id.
    function _anchorThree() internal returns (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) {
        leaves = new bytes32[](3);
        for (uint64 i = 0; i < 3; i++) {
            cores[i] = _core(devId, i, 90);
            leaves[i] = keccak256(abi.encodePacked(sha256(cores[i])));
        }
        bytes32 root = _hashPair(_hashPair(leaves[0], leaves[1]), leaves[2]);
        vm.prank(pub);
        rootId = att.publishRoot(root, 3, 1, 2);
    }

    function _proof(bytes32[] memory leaves, uint256 i) internal pure returns (bytes32[] memory p) {
        if (i == 2) {
            p = new bytes32[](1);
            p[0] = _hashPair(leaves[0], leaves[1]);
        } else {
            p = new bytes32[](2);
            p[0] = leaves[1 - i];
            p[1] = leaves[2];
        }
    }

    // ------------------------------------------------------------ device registry

    function test_register_and_read() public view {
        (bytes32 x, bytes32 y, uint8 status, address m,,,) = reg.device(devId);
        assertEq(x, devX);
        assertEq(y, devY);
        assertEq(status, 1);
        assertEq(m, mfr);
        assertTrue(reg.isActive(devId));
        assertEq(reg.deviceCount(), 1);
    }

    function test_register_onlyManufacturer() public {
        (uint256 x, uint256 y) = vm.publicKeyP256(OTHER_PK);
        bytes32 id = keccak256(abi.encodePacked(bytes32(x), bytes32(y)));
        vm.expectRevert(DeviceRegistry.NotManufacturer.selector);
        reg.register(id, bytes32(x), bytes32(y), 0);
    }

    function test_register_badId() public {
        (uint256 x, uint256 y) = vm.publicKeyP256(OTHER_PK);
        vm.prank(mfr);
        vm.expectRevert(DeviceRegistry.BadId.selector);
        reg.register(bytes32(uint256(1)), bytes32(x), bytes32(y), 0);
    }

    function test_register_offCurve() public {
        bytes32 x = bytes32(uint256(1));
        bytes32 y = bytes32(uint256(2));
        vm.prank(mfr);
        vm.expectRevert(DeviceRegistry.BadKey.selector);
        reg.register(keccak256(abi.encodePacked(x, y)), x, y, 0);
    }

    function test_register_twice() public {
        vm.prank(mfr);
        vm.expectRevert(DeviceRegistry.AlreadyRegistered.selector);
        reg.register(devId, devX, devY, 0);
    }

    function test_selfRevoke() public {
        (bytes32 r, bytes32 s) = _sign(DEV_PK, reg.revokeDigest(devId));
        reg.revoke(devId, r, s); // anyone may submit it
        assertFalse(reg.isActive(devId));
    }

    function test_selfRevoke_wrongKey() public {
        (bytes32 r, bytes32 s) = _sign(OTHER_PK, reg.revokeDigest(devId));
        vm.expectRevert(DeviceRegistry.BadSignature.selector);
        reg.revoke(devId, r, s);
    }

    function test_manufacturerRevoke() public {
        vm.prank(mfr);
        reg.revokeByManufacturer(devId);
        assertFalse(reg.isActive(devId));
    }

    // ------------------------------------------------------------ pages

    function test_verifyPage_allThree() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        for (uint256 i = 0; i < 3; i++) {
            (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[i]));
            assertEq(uint8(att.checkPage(cores[i], r, s, _proof(leaves, i), rootId, 80)), 0);
            assertTrue(att.verifyPage(cores[i], r, s, _proof(leaves, i), rootId, 80));
        }
    }

    function test_tamperedHuman_notInRoot() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        bytes memory c = cores[0];
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(c));
        c[167] = bytes1(uint8(100)); // try to raise the HUMAN score after the fact
        assertEq(uint8(att.checkPage(c, r, s, _proof(leaves, 0), rootId, 0)), uint8(AttestationRegistry.Check.NotInRoot));
    }

    function test_wrongSigner() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(OTHER_PK, sha256(cores[1]));
        assertEq(
            uint8(att.checkPage(cores[1], r, s, _proof(leaves, 1), rootId, 0)),
            uint8(AttestationRegistry.Check.BadSignature)
        );
    }

    function test_highS_rejected() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[1]));
        bytes32 highS = bytes32(N - uint256(s));
        assertEq(
            uint8(att.checkPage(cores[1], r, highS, _proof(leaves, 1), rootId, 0)),
            uint8(AttestationRegistry.Check.BadSignature)
        );
    }

    function test_lowHuman() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[2]));
        assertEq(
            uint8(att.checkPage(cores[2], r, s, _proof(leaves, 2), rootId, 95)), uint8(AttestationRegistry.Check.LowHuman)
        );
    }

    function test_unknownRoot_and_badLength() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[0]));
        assertEq(
            uint8(att.checkPage(cores[0], r, s, _proof(leaves, 0), rootId + 1, 0)),
            uint8(AttestationRegistry.Check.UnknownRoot)
        );
        assertEq(
            uint8(att.checkPage(hex"01", r, s, _proof(leaves, 0), rootId, 0)), uint8(AttestationRegistry.Check.BadLength)
        );
    }

    function test_unknownDevice() public {
        (uint256 x, uint256 y) = vm.publicKeyP256(OTHER_PK);
        bytes32 id = keccak256(abi.encodePacked(bytes32(x), bytes32(y)));
        bytes memory c = _core(id, 0, 90);
        bytes32 leaf = keccak256(abi.encodePacked(sha256(c)));
        vm.prank(pub);
        uint256 rootId = att.publishRoot(leaf, 1, 0, 0);
        (bytes32 r, bytes32 s) = _sign(OTHER_PK, sha256(c));
        assertEq(
            uint8(att.checkPage(c, r, s, new bytes32[](0), rootId, 0)), uint8(AttestationRegistry.Check.UnknownDevice)
        );
    }

    function test_revokedAfterAnchor_stillValid_revokedBefore_invalid() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[0]));
        vm.warp(block.timestamp + 100);
        vm.prank(mfr);
        reg.revokeByManufacturer(devId);
        // anchored before the revocation: the key was still trusted when the page was sealed
        assertTrue(att.verifyPage(cores[0], r, s, _proof(leaves, 0), rootId, 0));
        // a new root after the revocation is not trusted
        bytes32 leaf0 = keccak256(abi.encodePacked(sha256(cores[0])));
        vm.prank(pub);
        uint256 later = att.publishRoot(leaf0, 1, 0, 0);
        assertEq(
            uint8(att.checkPage(cores[0], r, s, new bytes32[](0), later, 0)),
            uint8(AttestationRegistry.Check.DeviceRevoked)
        );
    }

    function test_attestPage_emits() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(DEV_PK, sha256(cores[1]));
        vm.expectEmit(true, true, false, true);
        emit AttestationRegistry.PageVerified(rootId, devId, 1, 90, 0, sha256(cores[1]), address(this));
        att.attestPage(cores[1], r, s, _proof(leaves, 1), rootId, 50);
    }

    function test_attestPage_revertsWhenInvalid() public {
        (bytes[3] memory cores, bytes32[] memory leaves, uint256 rootId) = _anchorThree();
        (bytes32 r, bytes32 s) = _sign(OTHER_PK, sha256(cores[1]));
        vm.expectRevert(
            abi.encodeWithSelector(AttestationRegistry.PageInvalid.selector, AttestationRegistry.Check.BadSignature)
        );
        att.attestPage(cores[1], r, s, _proof(leaves, 1), rootId, 50);
    }

    function test_publishRoot_onlyPublisher() public {
        vm.expectRevert(AttestationRegistry.NotPublisher.selector);
        att.publishRoot(bytes32(0), 0, 0, 0);
    }

    function test_recordSession_once() public {
        vm.startPrank(pub);
        att.recordSession(bytes32("s1"), devId, bytes32("head"), 0, 59, 9700, 9500, true);
        AttestationRegistry.SessionRecord memory rec = att.getSession(bytes32("s1"));
        assertEq(rec.humanBps, 9700);
        assertTrue(rec.pass);
        vm.expectRevert(AttestationRegistry.SessionExists.selector);
        att.recordSession(bytes32("s1"), devId, bytes32("head"), 0, 59, 0, 0, false);
        vm.stopPrank();
    }

    // ------------------------------------------------------------ cross-language vectors

    /// Pages, signatures and Merkle proofs produced by the JS schema (packages/schema) must verify here.
    function test_vectors_from_js() public {
        string memory j = vm.readFile("../schema/vectors.json");
        bytes32 x = vm.parseJsonBytes32(j, ".device.x");
        bytes32 y = vm.parseJsonBytes32(j, ".device.y");
        bytes32 id = vm.parseJsonBytes32(j, ".device.id");
        assertEq(reg.deviceId(x, y), id, "device id rule");
        vm.prank(mfr);
        reg.register(id, x, y, 0);
        vm.prank(pub);
        uint256 rootId = att.publishRoot(vm.parseJsonBytes32(j, ".merkle.root"), 0, 0, 0);
        uint256 n = vm.parseJsonUint(j, ".merkle.count");
        for (uint256 i = 0; i < n; i++) {
            string memory p = string.concat(".pages[", vm.toString(i), "]");
            bytes memory core = vm.parseJsonBytes(j, string.concat(p, ".core"));
            assertEq(sha256(core), vm.parseJsonBytes32(j, string.concat(p, ".digest")), "digest");
            bytes32[] memory proof = vm.parseJsonBytes32Array(j, string.concat(p, ".proof"));
            bytes32 r = vm.parseJsonBytes32(j, string.concat(p, ".r"));
            bytes32 s = vm.parseJsonBytes32(j, string.concat(p, ".s"));
            assertEq(uint8(att.checkPage(core, r, s, proof, rootId, 0)), 0, "js page verifies on-chain");
        }
    }
}
