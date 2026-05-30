// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/token/ERC721/IERC721.sol";

interface IERC8004IdentityRegistry is IERC721 {
    struct AgentRegistration {
        address owner;
        bytes32 agentHash;
        string metadataURI;
        uint256 registeredAt;
        bool active;
    }

    function registerAgent(address owner, bytes32 agentHash, string calldata metadataURI) external returns (uint256 agentId);
    function getAgent(uint256 agentId) external view returns (AgentRegistration memory);
    function agentCount() external view returns (uint256);
    function exists(uint256 agentId) external view returns (bool);
}
