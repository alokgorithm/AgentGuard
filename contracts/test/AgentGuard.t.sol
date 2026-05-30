// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/AgentGuardTrustScore.sol";
import "../src/AgentGuardRegistry.sol";

// Mock ERC-8004 Identity Registry for testing
contract MockIdentityRegistry is IERC8004IdentityRegistry {
    mapping(uint256 => AgentRegistration) public agents;
    mapping(uint256 => address) private _owners;
    uint256 public count;

    function registerAgent(address owner, bytes32 agentHash, string calldata metadataURI) external returns (uint256 agentId) {
        agentId = ++count;
        agents[agentId] = AgentRegistration(owner, agentHash, metadataURI, block.timestamp, true);
        _owners[agentId] = owner;
    }

    function getAgent(uint256 agentId) external view returns (AgentRegistration memory) {
        return agents[agentId];
    }

    function agentCount() external view returns (uint256) {
        return count;
    }

    function exists(uint256 agentId) external view returns (bool) {
        return agents[agentId].active;
    }

    function ownerOf(uint256 agentId) external view returns (address) {
        return _owners[agentId];
    }

    function balanceOf(address) external pure returns (uint256) { return 0; }
    function approve(address, uint256) external pure {}
    function getApproved(uint256) external pure returns (address) { return address(0); }
    function setApprovalForAll(address, bool) external pure {}
    function isApprovedForAll(address, address) external pure returns (bool) { return false; }
    function transferFrom(address, address, uint256) external pure {}
    function safeTransferFrom(address, address, uint256) external pure {}
    function safeTransferFrom(address, address, uint256, bytes calldata) external pure {}
    function supportsInterface(bytes4) external pure returns (bool) { return true; }
}

contract AgentGuardTest is Test {
    MockIdentityRegistry public identity;
    AgentGuardTrustScore public trustScore;
    AgentGuardRegistry public registry;

    address public owner = address(1);
    address public oracle = address(2);
    address public agentOwner = address(3);

    uint256 public agentId;

    function setUp() public {
        vm.startPrank(owner);
        identity = new MockIdentityRegistry();
        trustScore = new AgentGuardTrustScore(address(identity));
        registry = new AgentGuardRegistry(address(identity));
        vm.stopPrank();

        // Register mock agent
        agentId = identity.registerAgent(agentOwner, keccak256("agent1"), "ipfs://agent1");

        // Authorize oracle
        vm.prank(owner);
        trustScore.authorizeOracle(oracle, true);
    }

    function test_RecordDetection() public {
        bytes32 detectionId = keccak256("detection1");

        vm.prank(oracle);
        trustScore.recordDetection(detectionId, agentId, 0, 5, "ipfs://evidence1");

        AgentGuardTrustScore.Detection memory d = trustScore.getDetection(detectionId);
        assertEq(d.agentId, agentId);
        assertEq(d.severity, 5);
        assertTrue(d.active);
    }

    function test_ComputeAndWriteScore() public {
        // Record a detection first
        bytes32 detectionId = keccak256("detection1");
        vm.prank(oracle);
        trustScore.recordDetection(detectionId, agentId, 0, 5, "ipfs://evidence1");

        TrustScoreMath.ScoreComponents memory components = TrustScoreMath.ScoreComponents({
            washTrading: 10e18,
            mevAggression: 5e18,
            oracleAnomaly: 0,
            sybilMembership: 0,
            cleanHistoryBonus: 5e18
        });

        vm.prank(oracle);
        trustScore.computeAndWriteScore(agentId, components);

        AgentGuardTrustScore.TrustScore memory ts = trustScore.getTrustScore(agentId);
        assertEq(ts.score, 85); // 100 - 2.5 - 1.0 + 0.75 ≈ 85
        assertEq(ts.updateCount, 1);
    }

    function test_UnauthorizedOracleReverts() public {
        bytes32 detectionId = keccak256("detection1");

        vm.prank(address(99));
        vm.expectRevert(abi.encodeWithSelector(AgentGuardTrustScore.UnauthorizedOracle.selector, address(99)));
        trustScore.recordDetection(detectionId, agentId, 0, 5, "ipfs://evidence1");
    }

    function test_AgentNotRegisteredReverts() public {
        bytes32 detectionId = keccak256("detection1");

        vm.prank(oracle);
        vm.expectRevert(abi.encodeWithSelector(AgentGuardTrustScore.AgentNotRegistered.selector, 999));
        trustScore.recordDetection(detectionId, 999, 0, 5, "ipfs://evidence1");
    }

    function test_RegistryLinkWallet() public {
        address wallet = address(4);

        vm.prank(agentOwner);
        registry.linkWallet(agentId, wallet);

        address[] memory wallets = registry.getLinkedWallets(agentId);
        assertEq(wallets.length, 1);
        assertEq(wallets[0], wallet);
    }

    function test_GetScoreWithBreakdown() public {
        TrustScoreMath.ScoreComponents memory components = TrustScoreMath.ScoreComponents({
            washTrading: 0,
            mevAggression: 0,
            oracleAnomaly: 0,
            sybilMembership: 0,
            cleanHistoryBonus: 0
        });

        vm.prank(oracle);
        trustScore.computeAndWriteScore(agentId, components);

        (
            uint256 score,
            uint256 lastUpdated,
            uint256 updateCount,
            uint256 wash,
            uint256 mev,
            uint256 oracle,
            uint256 sybil,
            uint256 clean
        ) = trustScore.getScoreWithBreakdown(agentId);

        assertEq(score, 100);
        assertEq(updateCount, 1);
        assertEq(wash, 0);
    }

    function test_BatchScores() public {
        uint256 agent2 = identity.registerAgent(agentOwner, keccak256("agent2"), "ipfs://agent2");

        TrustScoreMath.ScoreComponents memory c1 = TrustScoreMath.ScoreComponents(0,0,0,0,0);
        // 1e18 wash trading signal → deduction = (1e18 * 25e18) / 1e18 = 25 → score = 75
        TrustScoreMath.ScoreComponents memory c2 = TrustScoreMath.ScoreComponents(1e18,0,0,0,0);

        vm.startPrank(oracle);
        trustScore.computeAndWriteScore(agentId, c1);
        trustScore.computeAndWriteScore(agent2, c2);
        vm.stopPrank();

        uint256[] memory ids = new uint256[](2);
        ids[0] = agentId;
        ids[1] = agent2;

        (uint256[] memory scores, uint256[] memory timestamps) = trustScore.getBatchTrustScores(ids);
        assertEq(scores[0], 100);
        assertEq(scores[1], 75); // 100 - (1e18 * 25e18 / 1e18) = 100 - 25 = 75
        assertTrue(scores[1] < scores[0]);
    }
}
