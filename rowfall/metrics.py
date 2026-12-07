"""Standard log-parsing metrics on Loghub ground truth.

GA (grouping accuracy): a line counts as correct when the set of lines sharing its predicted
template is exactly the set sharing its ground-truth template.
PA (parsing accuracy): a line counts as correct when its predicted template string equals the
ground-truth template (both normalised the same way).
"""

from __future__ import annotations

from collections import defaultdict

from .templates import normalize


def grouping_accuracy(pred_ids: list[str], gt_ids: list[str]) -> float:
    pred_groups: dict[str, set[int]] = defaultdict(set)
    gt_groups: dict[str, set[int]] = defaultdict(set)
    for i, (p, g) in enumerate(zip(pred_ids, gt_ids)):
        pred_groups[p].add(i)
        gt_groups[g].add(i)
    correct = 0
    for p, members in pred_groups.items():
        gts = {gt_ids[i] for i in members}
        if len(gts) == 1 and gt_groups[next(iter(gts))] == members:
            correct += len(members)
    return correct / max(1, len(gt_ids))


def parsing_accuracy(pred_templates: list[str], gt_templates: list[str]) -> float:
    ok = sum(normalize(p) == normalize(g) for p, g in zip(pred_templates, gt_templates))
    return ok / max(1, len(gt_templates))


def template_counts(pred_ids: list[str], gt_ids: list[str]) -> dict:
    return {"pred": len(set(pred_ids)), "gt": len(set(gt_ids))}
