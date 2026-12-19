from __future__ import annotations

from dataclasses import dataclass

from backend.algorithms.models import (
    Bundle,
    NotReady,
    Snapshot,
    Status,
    open_need,
)
from backend.algorithms.priority import claim_key, claim_rationale, urgency_rank


@dataclass(frozen=True)
class ClaimCandidate:
    bundleId: str
    requestId: str
    quantity: int
    expectedBundleVersion: int
    expectedRequestVersion: int
    urgency: str
    openNeed: int
    slack: int
    rank: int
    rationale: tuple[str, ...]


@dataclass(frozen=True)
class ClaimRecommendations:
    status: Status
    perBundle: tuple[tuple[str, tuple[ClaimCandidate, ...]], ...]
    skipped: tuple[tuple[str, str], ...]


def recommend_claims(
    snapshot: Snapshot,
    *,
    per_bundle_limit: int = 3,
) -> ClaimRecommendations:
    per_bundle: list[tuple[int, int, str, tuple[ClaimCandidate, ...]]] = []
    skipped: list[tuple[str, str]] = []

    for bundle in snapshot.bundles:
        if bundle.status != "available":
            skipped.append((bundle.id, "bundle_not_available"))
            continue

        eligible = [
            r
            for r in snapshot.requests
            if r.item == bundle.item and open_need(r) >= bundle.quantity
        ]
        if not eligible:
            skipped.append((bundle.id, "insufficient_open_need"))
            continue

        eligible.sort(key=lambda r: claim_key(bundle, r))
        limited = eligible[:per_bundle_limit]
        candidates = tuple(
            ClaimCandidate(
                bundleId=bundle.id,
                requestId=r.id,
                quantity=bundle.quantity,
                expectedBundleVersion=bundle.version,
                expectedRequestVersion=r.version,
                urgency=r.urgency,
                openNeed=open_need(r),
                slack=open_need(r) - bundle.quantity,
                rank=idx + 1,
                rationale=claim_rationale(bundle, r),
            )
            for idx, r in enumerate(limited)
        )
        best_urg = urgency_rank(candidates[0].urgency)
        per_bundle.append((-best_urg, -bundle.quantity, bundle.id, candidates))

    per_bundle.sort(key=lambda x: (x[0], x[1], x[2]))
    ordered_per_bundle = tuple((b_id, cands) for _, _, b_id, cands in per_bundle)
    status: Status = "READY" if ordered_per_bundle else "NO_ELIGIBLE_REQUEST"

    return ClaimRecommendations(
        status=status,
        perBundle=ordered_per_bundle,
        skipped=tuple(skipped),
    )


def materialize_claim_body(candidate: ClaimCandidate) -> dict[str, str | int]:
    if candidate.quantity < 1:
        raise NotReady("Candidate quantity must be >= 1")
    return {
        "requestId": candidate.requestId,
        "expectedBundleVersion": candidate.expectedBundleVersion,
        "expectedRequestVersion": candidate.expectedRequestVersion,
    }
