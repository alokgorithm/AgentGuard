// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

library TrustScoreMath {
    uint256 public constant MAX_SCORE = 100;
    uint256 public constant MIN_SCORE = 0;

    struct ScoreComponents {
        uint256 washTrading;
        uint256 mevAggression;
        uint256 oracleAnomaly;
        uint256 sybilMembership;
        uint256 cleanHistoryBonus;
    }

    function calculateTrustScore(
        uint256 baseScore,
        ScoreComponents memory components,
        uint256[5] memory weights
    ) internal pure returns (uint256) {
        uint256 deduction = 
            (components.washTrading * weights[0]) / 1e18 +
            (components.mevAggression * weights[1]) / 1e18 +
            (components.oracleAnomaly * weights[2]) / 1e18 +
            (components.sybilMembership * weights[3]) / 1e18;

        uint256 bonus = (components.cleanHistoryBonus * weights[4]) / 1e18;

        if (deduction > baseScore) {
            baseScore = 0;
        } else {
            baseScore -= deduction;
        }

        baseScore += bonus;
        if (baseScore > MAX_SCORE) baseScore = MAX_SCORE;

        return baseScore;
    }

    function normalize(uint256 value, uint256 max) internal pure returns (uint256) {
        if (max == 0) return 0;
        return (value * 1e18) / max;
    }
}
