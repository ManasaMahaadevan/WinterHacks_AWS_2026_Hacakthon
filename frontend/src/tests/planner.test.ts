import { describe, expect, it } from "vitest";
import {
  RITH_REVIEW_BOARD_FIXTURE,
  RVVK_PROPOSAL_FIXTURES,
} from "../contracts/devFixtures.ts";
import {
  isProposalApprovable,
  parseRedistributionProposalJson,
  verifyProposalFreshnessAgainstBoard,
} from "../services/planner.ts";

describe("RVVK planner contract & freshness verification", () => {
  it("validates READY proposal and returns FRESH on matching board versions", () => {
    const raw = JSON.stringify(RVVK_PROPOSAL_FIXTURES.ready_20_30.proposal);
    const parsed = parseRedistributionProposalJson(raw);
    const freshness = verifyProposalFreshnessAgainstBoard(parsed, RITH_REVIEW_BOARD_FIXTURE);

    expect(parsed.status).toBe("READY");
    expect(freshness.status).toBe("FRESH");
    expect(freshness.recomputeRequired).toBe(false);
    expect(isProposalApprovable(parsed, freshness)).toBe(true);
  });

  it("detects STALE_SNAPSHOT when a removed destination request version drifts", () => {
    const proposal = RVVK_PROPOSAL_FIXTURES.removed_destination.proposal;
    const driftedBoard = {
      ...RITH_REVIEW_BOARD_FIXTURE,
      requests: RITH_REVIEW_BOARD_FIXTURE.requests.map((r) =>
        r.id === "A-blanket" ? { ...r, version: 4 } : r,
      ),
    };

    const freshness = verifyProposalFreshnessAgainstBoard(proposal, driftedBoard);
    expect(freshness.status).toBe("STALE_SNAPSHOT");
    expect(freshness.recomputeRequired).toBe(true);
    expect(freshness.changes).toHaveLength(1);
    expect(freshness.changes[0]?.id).toBe("A-blanket");
    expect(freshness.advisory.length).toBeGreaterThan(0);
    expect(isProposalApprovable(proposal, freshness)).toBe(false);
  });

  it("blocks approval for INSUFFICIENT_CAPACITY and LIMIT_EXCEEDED proposals", () => {
    const insufficient = RVVK_PROPOSAL_FIXTURES.insufficient_capacity.proposal;
    const limitExceeded = RVVK_PROPOSAL_FIXTURES.limit_exceeded.proposal;

    const freshMock = {
      status: "FRESH" as const,
      recomputeRequired: false,
      reasons: [],
      advisory: [],
      changes: [],
    };

    expect(insufficient.shortage).toBe(20);
    expect(isProposalApprovable(insufficient, freshMock)).toBe(false);
    expect(limitExceeded.shortage).toBe(0);
    expect(isProposalApprovable(limitExceeded, freshMock)).toBe(false);
  });

  it("rejects malformed proposals per Phase 4a INVALID_PROPOSAL audit rules", () => {
    const bad = JSON.stringify({
      assignmentId: "AS1",
      status: "READY",
      reasons: [],
      stops: [],
      removed: [],
      captured: {
        assignment: ["OTHER", 1],
        bundle: ["B1", 1],
        requests: [],
        involvedRequests: [],
      },
    });
    expect(() => parseRedistributionProposalJson(bad)).toThrow(/INVALID_PROPOSAL/);
  });
});
