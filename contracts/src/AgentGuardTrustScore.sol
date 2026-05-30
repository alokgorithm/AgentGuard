// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/access/Ownable.sol";
import "@openzeppelin/security/ReentrancyGuard.sol";
import "./interfaces/IERC8004IdentityRegistry.sol";
import "./libraries/TrustScoreMath.sol";

/**
 * @title AgentGuardTrustScore
 * @notice On-chain trust & safety layer for ERC-8004 agents on Mantle.
 *         Computes and stores verifiable Trust Scores (0-100) linked to
 *         agent identity NFTs. Every score update is auditable with citable
 *         on-chain incident evidence.
 * @dev Deployed for The Turing Test Hackathon 2026 — AI Alpha & Data track.
 */
contract AgentGuardTrustScore is Ownable, ReentrancyGuard {
    using TrustScoreMath for uint256;

    /*//////////////////////////////////////////////////////////////
                               ERRORS
    //////////////////////////////////////////////////////////////*/
    error AgentNotRegistered(uint256 agentId);
    error InvalidScore(uint256 score);
    error UnauthorizedOracle(address caller);
    error DetectionAlreadyRecorded(bytes32 detectionId);
    error WeightSumMismatch();

    /*//////////////////////////////////////////////////////////////
                               EVENTS
    //////////////////////////////////////////////////////////////*/
    event TrustScoreUpdated(
        uint256 indexed agentId,
        uint256 newScore,
        uint256 oldScore,
        bytes32[] detectionIds,
        uint256 timestamp
    );

    event DetectionRecorded(
        bytes32 indexed detectionId,
        uint256 indexed agentId,
        uint8 detectionType,
        uint8 severity,
        uint256 blockNumber,
        string evidenceURI
    );

    event WeightsUpdated(uint256[5] newWeights);
    event OracleAuthorized(address indexed oracle, bool authorized);
    event BaseScoreUpdated(uint256 newBaseScore);

    /*//////////////////////////////////////////////////////////////
                               STRUCTS
    //////////////////////////////////////////////////////////////*/
    struct TrustScore {
        uint256 score;
        uint256 lastUpdated;
        uint256 updateCount;
        bytes32[] detectionHistory;
        TrustScoreMath.ScoreComponents components;
    }

    struct Detection {
        uint256 agentId;
        uint8 detectionType; // 0=wash, 1=mev, 2=oracle, 3=sybil
        uint8 severity;      // 0-10
        uint256 blockNumber;
        string evidenceURI;  // IPFS / Arweave link to LLM report + raw data
        uint256 timestamp;
        bool active;
    }

    /*//////////////////////////////////////////////////////////////
                               STATE
    //////////////////////////////////////////////////////////////*/
    IERC8004IdentityRegistry public immutable identityRegistry;

    // agentId => TrustScore
    mapping(uint256 => TrustScore) public scores;

    // detectionId => Detection
    mapping(bytes32 => Detection) public detections;

    // Authorized oracle nodes (detection engine writeback addresses)
    mapping(address => bool) public authorizedOracles;

    // Scoring weights [w1, w2, w3, w4, w5] in 1e18 precision
    uint256[5] public weights = [
        25e18,  // wash trading
        20e18,  // MEV aggression
        20e18,  // oracle anomaly
        20e18,  // Sybil membership
        15e18   // clean history bonus
    ];

    uint256 public baseScore = 100;
    uint256 public constant VERSION = 1;

    /*//////////////////////////////////////////////////////////////
                            CONSTRUCTOR
    //////////////////////////////////////////////////////////////*/
    constructor(address _identityRegistry) Ownable(msg.sender) {
        identityRegistry = IERC8004IdentityRegistry(_identityRegistry);
    }

    /*//////////////////////////////////////////////////////////////
                            MODIFIERS
    //////////////////////////////////////////////////////////////*/
    modifier onlyOracle() {
        if (!authorizedOracles[msg.sender]) revert UnauthorizedOracle(msg.sender);
        _;
    }

    modifier validAgent(uint256 agentId) {
        if (!identityRegistry.exists(agentId)) revert AgentNotRegistered(agentId);
        _;
    }

    /*//////////////////////////////////////////////////////////////
                         ADMIN FUNCTIONS
    //////////////////////////////////////////////////////////////*/
    function authorizeOracle(address oracle, bool authorized) external onlyOwner {
        authorizedOracles[oracle] = authorized;
        emit OracleAuthorized(oracle, authorized);
    }

    function updateWeights(uint256[5] calldata newWeights) external onlyOwner {
        uint256 sum = newWeights[0] + newWeights[1] + newWeights[2] + newWeights[3] + newWeights[4];
        if (sum != 100e18) revert WeightSumMismatch();
        weights = newWeights;
        emit WeightsUpdated(newWeights);
    }

    function updateBaseScore(uint256 newBaseScore) external onlyOwner {
        if (newBaseScore > 100) revert InvalidScore(newBaseScore);
        baseScore = newBaseScore;
        emit BaseScoreUpdated(newBaseScore);
    }

    /*//////////////////////////////////////////////////////////////
                      DETECTION RECORDING
    //////////////////////////////////////////////////////////////*/
    /**
     * @notice Record a detection incident from the off-chain engine.
     * @param detectionId Unique hash of the detection (keccak256 of evidence)
     * @param agentId ERC-8004 agent identity token ID
     * @param detectionType 0=wash, 1=mev, 2=oracle, 3=sybil
     * @param severity 0-10 severity rating
     * @param evidenceURI IPFS/Arweave URI to full evidence + LLM report
     */
    function recordDetection(
        bytes32 detectionId,
        uint256 agentId,
        uint8 detectionType,
        uint8 severity,
        string calldata evidenceURI
    ) external onlyOracle validAgent(agentId) {
        if (detections[detectionId].active) revert DetectionAlreadyRecorded(detectionId);
        if (severity > 10) revert InvalidScore(severity);

        detections[detectionId] = Detection({
            agentId: agentId,
            detectionType: detectionType,
            severity: severity,
            blockNumber: block.number,
            evidenceURI: evidenceURI,
            timestamp: block.timestamp,
            active: true
        });

        scores[agentId].detectionHistory.push(detectionId);

        emit DetectionRecorded(detectionId, agentId, detectionType, severity, block.number, evidenceURI);
    }

    /*//////////////////////////////////////////////////////////////
                       TRUST SCORE COMPUTATION
    //////////////////////////////////////////////////////////////*/
    /**
     * @notice Compute and write a new Trust Score for an agent.
     *         Callable by oracle after batch detection analysis.
     */
    function computeAndWriteScore(
        uint256 agentId,
        TrustScoreMath.ScoreComponents calldata components
    ) external onlyOracle validAgent(agentId) nonReentrant {
        uint256 oldScore = scores[agentId].score;

        uint256 newScore = TrustScoreMath.calculateTrustScore(
            baseScore,
            components,
            weights
        );

        scores[agentId] = TrustScore({
            score: newScore,
            lastUpdated: block.timestamp,
            updateCount: oldScore == 0 ? 1 : scores[agentId].updateCount + 1,
            detectionHistory: scores[agentId].detectionHistory,
            components: components
        });

        emit TrustScoreUpdated(
            agentId,
            newScore,
            oldScore,
            scores[agentId].detectionHistory,
            block.timestamp
        );
    }

    /*//////////////////////////////////////////////////////////////
                         VIEW FUNCTIONS
    //////////////////////////////////////////////////////////////*/
    function getTrustScore(uint256 agentId) external view returns (TrustScore memory) {
        return scores[agentId];
    }

    function getDetection(bytes32 detectionId) external view returns (Detection memory) {
        return detections[detectionId];
    }

    function getAgentDetectionHistory(uint256 agentId) external view returns (bytes32[] memory) {
        return scores[agentId].detectionHistory;
    }

    function getScoreWithBreakdown(uint256 agentId)
        external
        view
        returns (
            uint256 score,
            uint256 lastUpdated,
            uint256 updateCount,
            uint256 washTrading,
            uint256 mevAggression,
            uint256 oracleAnomaly,
            uint256 sybilMembership,
            uint256 cleanHistoryBonus
        )
    {
        TrustScore storage ts = scores[agentId];
        return (
            ts.score,
            ts.lastUpdated,
            ts.updateCount,
            ts.components.washTrading,
            ts.components.mevAggression,
            ts.components.oracleAnomaly,
            ts.components.sybilMembership,
            ts.components.cleanHistoryBonus
        );
    }

    function getBatchTrustScores(uint256[] calldata agentIds)
        external
        view
        returns (uint256[] memory scoreList, uint256[] memory lastUpdatedList)
    {
        scoreList = new uint256[](agentIds.length);
        lastUpdatedList = new uint256[](agentIds.length);
        for (uint256 i = 0; i < agentIds.length; i++) {
            scoreList[i] = scores[agentIds[i]].score;
            lastUpdatedList[i] = scores[agentIds[i]].lastUpdated;
        }
    }
}
