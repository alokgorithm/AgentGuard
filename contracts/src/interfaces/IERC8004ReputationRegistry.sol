// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IERC8004ReputationRegistry {
    struct Feedback {
        address submitter;
        uint256 agentId;
        uint8 score; // 0-100
        string tag;
        uint256 timestamp;
        bytes32 metadataHash;
    }

    function submitFeedback(uint256 agentId, uint8 score, string calldata tag, bytes32 metadataHash) external;
    function getFeedbackCount(uint256 agentId) external view returns (uint256);
    function getAverageScore(uint256 agentId) external view returns (uint256);
}
