"""Drain (He et al., ICWS 2017) via the drain3 package: the standard non-LLM log parser."""

from __future__ import annotations

import logging

from drain3 import TemplateMiner
from drain3.masking import MaskingInstruction
from drain3.template_miner_config import TemplateMinerConfig

logging.getLogger("drain3").setLevel(logging.WARNING)


def drain(lines: list[str], *, masking: bool = True, sim_th: float = 0.4, depth: int = 4):
    cfg = TemplateMinerConfig()
    cfg.drain_sim_th = sim_th
    cfg.drain_depth = depth
    cfg.profiling_enabled = False
    cfg.parametrize_numeric_tokens = True
    cfg.mask_prefix = "<"
    cfg.mask_suffix = ">"
    if masking:
        cfg.masking_instructions = [
            MaskingInstruction(r"((?<=[^A-Za-z0-9])|^)(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?)((?=[^A-Za-z0-9])|$)", "*"),
            MaskingInstruction(r"((?<=[^A-Za-z0-9])|^)(0x[a-fA-F0-9]+)((?=[^A-Za-z0-9])|$)", "*"),
            MaskingInstruction(r"((?<=[^A-Za-z0-9])|^)([\-\+]?\d+(\.\d+)?)((?=[^A-Za-z0-9])|$)", "*"),
        ]
    tm = TemplateMiner(config=cfg)
    cluster_ids = [tm.add_log_message(ln.strip())["cluster_id"] for ln in lines]
    clusters = {c.cluster_id: c.get_template() for c in tm.drain.clusters}
    ids = [f"D{c}" for c in cluster_ids]
    templates = [clusters[c] for c in cluster_ids]
    return ids, templates
