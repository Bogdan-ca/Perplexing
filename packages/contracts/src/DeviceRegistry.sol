// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {P256} from "@openzeppelin/contracts/utils/cryptography/P256.sol";

/// @title PERPLEX device registry
/// @notice The public, append-only list of genuine PERPLEX bands: one P-256 public key per band.
///         Only the manufacturer can add a band. A band can revoke itself (signed by its own key),
///         and the manufacturer can revoke a lost or broken one. Nothing biometric is stored here.
contract DeviceRegistry {
    enum Status {
        None,
        Active,
        Revoked
    }

    struct Device {
        bytes32 x;
        bytes32 y;
        Status status;
        address mfr;
        uint64 registeredAt;
        uint64 revokedAt;
        bytes32 fw;
    }

    address public manufacturer;
    mapping(bytes32 => Device) private _devices;
    bytes32[] public deviceIds;

    event DeviceRegistered(bytes32 indexed id, bytes32 x, bytes32 y, bytes32 fw, address indexed mfr);
    event DeviceRevoked(bytes32 indexed id, bool bySelf);
    event ManufacturerChanged(address indexed previous, address indexed next);

    error NotManufacturer();
    error BadId();
    error BadKey();
    error AlreadyRegistered();
    error NotActive();
    error BadSignature();

    constructor(address mfr) {
        manufacturer = mfr;
        emit ManufacturerChanged(address(0), mfr);
    }

    modifier onlyManufacturer() {
        if (msg.sender != manufacturer) revert NotManufacturer();
        _;
    }

    /// @notice device_id = keccak256(x || y), the same rule the band, the app and the verifier use.
    function deviceId(bytes32 x, bytes32 y) public pure returns (bytes32) {
        return keccak256(abi.encodePacked(x, y));
    }

    function register(bytes32 id, bytes32 x, bytes32 y, bytes32 fw) external onlyManufacturer {
        if (id != deviceId(x, y)) revert BadId();
        if (!P256.isValidPublicKey(x, y)) revert BadKey();
        if (_devices[id].status != Status.None) revert AlreadyRegistered();
        _devices[id] = Device(x, y, Status.Active, msg.sender, uint64(block.timestamp), 0, fw);
        deviceIds.push(id);
        emit DeviceRegistered(id, x, y, fw, msg.sender);
    }

    /// @notice The message hash a band signs to revoke itself. Bound to this chain and this contract.
    function revokeDigest(bytes32 id) public view returns (bytes32) {
        return sha256(abi.encodePacked("MYOSIG/revoke/v1", id, block.chainid, address(this)));
    }

    /// @notice Anyone may submit it, but only the band's own key can sign it.
    function revoke(bytes32 id, bytes32 r, bytes32 s) external {
        Device storage d = _devices[id];
        if (d.status != Status.Active) revert NotActive();
        if (!P256.verify(revokeDigest(id), r, s, d.x, d.y)) revert BadSignature();
        d.status = Status.Revoked;
        d.revokedAt = uint64(block.timestamp);
        emit DeviceRevoked(id, true);
    }

    function revokeByManufacturer(bytes32 id) external onlyManufacturer {
        Device storage d = _devices[id];
        if (d.status != Status.Active) revert NotActive();
        d.status = Status.Revoked;
        d.revokedAt = uint64(block.timestamp);
        emit DeviceRevoked(id, false);
    }

    function setManufacturer(address next) external onlyManufacturer {
        emit ManufacturerChanged(manufacturer, next);
        manufacturer = next;
    }

    function device(bytes32 id)
        external
        view
        returns (bytes32 x, bytes32 y, uint8 status, address mfr, uint64 registeredAt, uint64 revokedAt, bytes32 fw)
    {
        Device storage d = _devices[id];
        return (d.x, d.y, uint8(d.status), d.mfr, d.registeredAt, d.revokedAt, d.fw);
    }

    /// @notice What the attestation registry needs: the key, the status and when it was revoked (0 if not).
    function deviceKey(bytes32 id) external view returns (bytes32 x, bytes32 y, uint8 status, uint64 revokedAt) {
        Device storage d = _devices[id];
        return (d.x, d.y, uint8(d.status), d.revokedAt);
    }

    function isActive(bytes32 id) external view returns (bool) {
        return _devices[id].status == Status.Active;
    }

    function deviceCount() external view returns (uint256) {
        return deviceIds.length;
    }
}
