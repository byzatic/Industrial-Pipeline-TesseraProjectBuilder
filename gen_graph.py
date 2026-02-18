#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional


def new_id() -> str:
    return str(uuid.uuid4())


def org_node(
    *,
    data_type: str,
    data_name: str,
    node_name: str,
    downstream: List[str],
    segment_id: Optional[List[str]] = None,
    disable_mc_import_alarm: Optional[List[Any]] = None,
    grafana_url: str = "",
) -> Dict[str, Any]:
    return {
        "node_type": "org_node",
        "data_type": data_type,
        "data_name": data_name,
        "node_name": node_name,
        "segment_id": segment_id if segment_id is not None else [],
        "disable_mc_import_alarm": disable_mc_import_alarm if disable_mc_import_alarm is not None else [],
        "grafana_url": grafana_url,
        "downstream": downstream,
        "node_id": new_id(),
    }


def data_node(
    *,
    data_type: str,
    data_name: str,
    node_name: str,
    segment_id: List[str],
    downstream: Optional[List[str]] = None,
    disable_mc_import_alarm: Optional[List[Any]] = None,
    grafana_url: str = "",
) -> Dict[str, Any]:
    return {
        "node_type": "data_node",
        "data_type": data_type,
        "data_name": data_name,
        "node_name": node_name,
        "segment_id": segment_id,
        "disable_mc_import_alarm": disable_mc_import_alarm if disable_mc_import_alarm is not None else [],
        "grafana_url": grafana_url,
        "downstream": downstream if downstream is not None else [],
        "node_id": new_id(),
    }


def dump_yaml(obj: Any) -> str:
    """
    Минимальный YAML-дампер без внешних зависимостей.
    Поддерживает dict/list/str/int/float/bool/None.
    """
    def esc(s: str) -> str:
        if s == "":
            return "''"
        needs_quotes = any(ch in s for ch in [":", "#", "{", "}", "[", "]", ",", "&", "*", "!", "|", ">", "%", "@", "`", "\n"]) or s.strip() != s
        if needs_quotes:
            return "'" + s.replace("'", "''") + "'"
        return s

    def fmt(v: Any, indent: int) -> str:
        sp = "  " * indent
        if isinstance(v, dict):
            lines = []
            for k, val in v.items():
                if isinstance(val, (dict, list)):
                    lines.append(f"{sp}{k}:")
                    lines.append(fmt(val, indent + 1))
                else:
                    lines.append(f"{sp}{k}: {fmt(val, 0).lstrip()}")
            return "\n".join(lines)
        if isinstance(v, list):
            if not v:
                return f"{sp}[]"
            lines = []
            for item in v:
                if isinstance(item, (dict, list)):
                    lines.append(f"{sp}-")
                    lines.append(fmt(item, indent + 1))
                else:
                    lines.append(f"{sp}- {fmt(item, 0).lstrip()}")
            return "\n".join(lines)
        if v is None:
            return f"{sp}null"
        if isinstance(v, bool):
            return f"{sp}{'true' if v else 'false'}"
        if isinstance(v, (int, float)):
            return f"{sp}{v}"
        if isinstance(v, str):
            return f"{sp}{esc(v)}"
        return f"{sp}{esc(str(v))}"

    return fmt(obj, 0) + "\n"


@dataclass(frozen=True)
class SegmentTemplate:
    pump_metrics: List[str]
    pipeline_gradients: List[str]
    pipeline_segment: List[str]
    pipeline_quality: List[str]


DEFAULT_TEMPLATE = SegmentTemplate(
    pump_metrics=[
        "P_IN", "DP", "Q", "P_OUT", "T",
        "V_RMS", "T_BEARING", "I", "U", "N", "P_EL",
        "VALVE",
    ],
    pipeline_gradients=[
        "RATE_OF_PRESSURE_CHANGE",
        "RATE_OF_CHANGE_OF_FLOW",
        "RATE_OF_TEMPERATURE_CHANGE",
    ],
    pipeline_segment=[
        "DP_SEG",
        "DP_NORM",
        "DQ_SEG",
        "DT_SEG",
        "R_SEG",
        "ERR_P",
    ],
    pipeline_quality=[
        "MISSING_COUNT",
        "TIME_DESYNC",
        "CORR_MISMATCH",
    ],
)


def build_graph(
    *,
    project_name: str,
    project_version: str,
    segments_count: int,
    template: SegmentTemplate = DEFAULT_TEMPLATE,
) -> Dict[str, Any]:

    root_downstream_ids: List[str] = []
    nodes: List[Dict[str, Any]] = []

    root = org_node(
        data_type="tech_object",
        data_name="abstract",
        node_name="tech_object->abstract",
        downstream=[],
    )
    nodes.append(root)

    for i in range(1, segments_count + 1):
        seg_name = f"N_{i}"
        seg_id_value = [seg_name]

        seg_node = org_node(
            data_type="segment",
            data_name=seg_name,
            node_name=f"segment->{seg_name}",
            downstream=[],
        )
        nodes.append(seg_node)
        root_downstream_ids.append(seg_node["node_id"])

        # --- pump org node ---
        pump_leaf_ids: List[str] = []
        for m in template.pump_metrics:
            pump_leaf = data_node(
                data_type="pump_unit_data",
                data_name=m,
                node_name=f"pump_unit_data->{m}",
                segment_id=seg_id_value,
                downstream=[],
            )
            nodes.append(pump_leaf)
            pump_leaf_ids.append(pump_leaf["node_id"])

        pump_node = org_node(
            data_type="segment_unit",
            data_name="pump",
            node_name="segment_unit->pump",
            downstream=pump_leaf_ids,
        )
        nodes.append(pump_node)

        # --- pipeline org node ---
        pipeline_leaf_ids: List[str] = []

        for m in template.pipeline_gradients:
            leaf = data_node(
                data_type="pipeline_data",
                data_name=m,
                node_name=f"pipeline_data->{m}",
                segment_id=seg_id_value,
                downstream=[],
            )
            nodes.append(leaf)
            pipeline_leaf_ids.append(leaf["node_id"])

        for m in template.pipeline_segment:
            leaf = data_node(
                data_type="pipeline_data",
                data_name=m,
                node_name=f"pipeline_data->{m}",
                segment_id=seg_id_value,
                downstream=[],
            )
            nodes.append(leaf)
            pipeline_leaf_ids.append(leaf["node_id"])

        for m in template.pipeline_quality:
            leaf = data_node(
                data_type="pipeline_data",
                data_name=m,
                node_name=f"pipeline_data->{m}",
                segment_id=seg_id_value,
                downstream=[],
            )
            nodes.append(leaf)
            pipeline_leaf_ids.append(leaf["node_id"])

        pipeline_node = org_node(
            data_type="segment_unit",
            data_name="pipeline",
            node_name="segment_unit->pipeline",
            downstream=pipeline_leaf_ids,
        )
        nodes.append(pipeline_node)

        seg_node["downstream"] = [pump_node["node_id"], pipeline_node["node_id"]]

    root["downstream"] = root_downstream_ids

    graph = {
        "project_version": project_version,
        "project_name": project_name,
        "pqleta_config": [
            {
                "source_url": "http://84.38.187.106:44459/",
                "hosts": [],
                "import_by_type": [
                    {
                        "type_name": "aggregation_main",
                        "pqleta_id": "Status selectel_1 aggregation_main",
                        "labels_for_filtering": [
                            {"key": "aggregation_main", "value": "selectel_1"}
                        ],
                    }
                ],
            },
            {
                "source_url": "http://10.174.18.251:28459/",
                "hosts": [
                    {
                        "host_name": "10.174.18.251",
                        "fs_unit": [{"mountpoint": "/dev/mapper/ro-root"}],
                    }
                ],
                "import_by_type": [],
            },
        ],
        "nodes": nodes,
    }
    return graph


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate SingleRootStrictNestedNodeTree YAML graph")
    ap.add_argument("--segments", type=int, required=True, help="how many segments to generate (N_1..N_k)")
    ap.add_argument("--project-name", default="bpm_test_mcgen3")
    ap.add_argument("--project-version", default="v1.0.0-SingleRootStrictNestedNodeTree")
    ap.add_argument("--out", default="graph.yml", help="output yaml file")
    args = ap.parse_args()

    if args.segments <= 0:
        raise SystemExit("--segments must be > 0")

    graph = build_graph(
        project_name=args.project_name,
        project_version=args.project_version,
        segments_count=args.segments,
    )

    yaml_text = dump_yaml(graph)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(yaml_text)

    nodes = graph.get("nodes", [])
    total_nodes = len(nodes)

    # листья графа = data_node без downstream (data sources)
    data_sources = sum(
        1 for n in nodes
        if n.get("node_type") == "data_node" and not n.get("downstream")
    )

    print(
        f"OK: generated {args.out} with {args.segments} segments, "
        f"total nodes: {total_nodes}, data_sources: {data_sources}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())