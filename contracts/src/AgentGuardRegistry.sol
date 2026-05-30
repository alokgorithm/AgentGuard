// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/access/Ownable.sol";
import "./interfaces/IERC8004IdentityRegistry.sol";

/**
 * @title AgentGuardRegistry
 * @notice Companion registry that maps ERC-8004 agent IDs to their
 *         linked wallets, venues, and metadata. Enables the detection
 *         engine to resolve agent boundaries for Sybil and MEV analysis.
 */
contract AgentGuardRegistry is Ownable {
    /*//////////////////////////////////////////////////////////////
                               ERRORS
    //////////////////////////////////////////////////////////////*/
    error AgentNotFound(uint256 agentId);
    error WalletAlreadyLinked(uint256 agentId, address wallet);
    error NotAgentOwner(uint256 agentId);

    /*//////////////////////////////////////////////////////////////
                               EVENTS
    //////////////////////////////////////////////////////////////*/
    event WalletLinked(uint256 indexed agentId, address indexed wallet);
    event WalletUnlinked(uint256 indexed agentId, address indexed wallet);
    event VenueRegistered(uint256 indexed agentId, string venue);
    event MetadataUpdated(uint256 indexed agentId, string key, string value);

    /*//////////////////////////////////////////////////////////////
                               STRUCTS
    //////////////////////////////////////////////////////////////*/
    struct AgentProfile {
        address[] linkedWallets;
        string[] venues;
        mapping(string => string) metadata;
        uint256 createdAt;
        bool active;
    }

    /*//////////////////////////////////////////////////////////////
                               STATE
    //////////////////////////////////////////////////////////////*/
    IERC8004IdentityRegistry public immutable identityRegistry;
    mapping(uint256 => AgentProfile) public profiles;
    mapping(address => uint256[]) public walletToAgents;

    /*//////////////////////////////////////////////////////////////
                            CONSTRUCTOR
    //////////////////////////////////////////////////////////////*/
    constructor(address _identityRegistry) Ownable(msg.sender) {
        identityRegistry = IERC8004IdentityRegistry(_identityRegistry);
    }

    /*//////////////////////////////////////////////////////////////
                            MODIFIERS
    //////////////////////////////////////////////////////////////*/
    modifier onlyAgentOwner(uint256 agentId) {
        try identityRegistry.ownerOf(agentId) returns (address owner) {
            if (owner != msg.sender) revert NotAgentOwner(agentId);
        } catch {
            revert AgentNotFound(agentId);
        }
        _;
    }

    /*//////////////////////////////////////////////////////////////
                         PROFILE MANAGEMENT
    //////////////////////////////////////////////////////////////*/
    function linkWallet(uint256 agentId, address wallet) external onlyAgentOwner(agentId) {
        AgentProfile storage profile = profiles[agentId];

        for (uint256 i = 0; i < profile.linkedWallets.length; i++) {
            if (profile.linkedWallets[i] == wallet) revert WalletAlreadyLinked(agentId, wallet);
        }

        profile.linkedWallets.push(wallet);
        walletToAgents[wallet].push(agentId);

        if (profile.createdAt == 0) {
            profile.createdAt = block.timestamp;
            profile.active = true;
        }

        emit WalletLinked(agentId, wallet);
    }

    function unlinkWallet(uint256 agentId, address wallet) external onlyAgentOwner(agentId) {
        AgentProfile storage profile = profiles[agentId];
        uint256 len = profile.linkedWallets.length;

        for (uint256 i = 0; i < len; i++) {
            if (profile.linkedWallets[i] == wallet) {
                profile.linkedWallets[i] = profile.linkedWallets[len - 1];
                profile.linkedWallets.pop();
                emit WalletUnlinked(agentId, wallet);
                return;
            }
        }
    }

    function registerVenue(uint256 agentId, string calldata venue) external onlyAgentOwner(agentId) {
        profiles[agentId].venues.push(venue);
        emit VenueRegistered(agentId, venue);
    }

    function setMetadata(uint256 agentId, string calldata key, string calldata value) external onlyAgentOwner(agentId) {
        profiles[agentId].metadata[key] = value;
        emit MetadataUpdated(agentId, key, value);
    }

    /*//////////////////////////////////////////////////////////////
                         VIEW FUNCTIONS
    //////////////////////////////////////////////////////////////*/
    function getLinkedWallets(uint256 agentId) external view returns (address[] memory) {
        return profiles[agentId].linkedWallets;
    }

    function getVenues(uint256 agentId) external view returns (string[] memory) {
        return profiles[agentId].venues;
    }

    function getMetadata(uint256 agentId, string calldata key) external view returns (string memory) {
        return profiles[agentId].metadata[key];
    }

    function getAgentsByWallet(address wallet) external view returns (uint256[] memory) {
        return walletToAgents[wallet];
    }

    function getProfile(uint256 agentId)
        external
        view
        returns (
            address[] memory wallets,
            string[] memory venues,
            uint256 createdAt,
            bool active
        )
    {
        AgentProfile storage p = profiles[agentId];
        return (p.linkedWallets, p.venues, p.createdAt, p.active);
    }
}
