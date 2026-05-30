// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Script.sol";
import "../src/AgentGuardTrustScore.sol";
import "../src/AgentGuardRegistry.sol";

contract DeployAgentGuard is Script {
    // Mantle Sepolia ERC-8004 Identity Registry
    address constant IDENTITY_REGISTRY = 0x8004A818BFB912233c491871b3d84c89A494BD9e;

    // Mantle Mainnet ERC-8004 Identity Registry
    // address constant IDENTITY_REGISTRY = 0x8004A169FB4a3325136EB29fA0ceB6D2e539a432;

    function run() external {
        uint256 deployerPrivateKey = vm.envUint("PRIVATE_KEY");

        vm.startBroadcast(deployerPrivateKey);

        AgentGuardTrustScore trustScore = new AgentGuardTrustScore(IDENTITY_REGISTRY);
        AgentGuardRegistry registry = new AgentGuardRegistry(IDENTITY_REGISTRY);

        // Authorize a deployer-controlled oracle for initial setup
        trustScore.authorizeOracle(vm.addr(deployerPrivateKey), true);

        vm.stopBroadcast();

        console.log("AgentGuardTrustScore deployed at:", address(trustScore));
        console.log("AgentGuardRegistry deployed at:", address(registry));
    }
}
