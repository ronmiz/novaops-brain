"""ADR 0012: our own code is traced with @observe only, and the spans nest the way a reader
of Langfuse expects. Runs in a subprocess with dummy keys and an unreachable host, so nothing
reaches the real project; an in-memory exporter captures the spans instead."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PROBE = r'''
import json
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from langfuse import get_client, observe
from novaops import llm, vendor

exporter = InMemorySpanExporter()
get_client()._otel_tracer.span_processor.add_span_processor(SimpleSpanProcessor(exporter))

class FakeBedrock:
    def converse(self, **kwargs):
        return {"output": {"message": {"content": [{"toolUse": {"input": {"vendor_name": "Acme"}}}]}},
                "usage": {"inputTokens": 11, "outputTokens": 7}}
llm._bedrock = lambda: FakeBedrock()

llm.converse("outside any trace", tool=vendor.TOOL)          # the MCP reranker's situation

@observe(name="vendor-run", as_type="chain")
def case():
    return vendor.extract("Vendor: Acme", "acme_intake_form")
case()

spans = {s.context.span_id: s for s in exporter.get_finished_spans()}
print(json.dumps([{"name": s.name, "type": s.attributes.get("langfuse.observation.type"),
                   "parent": spans[s.parent.span_id].name if s.parent and s.parent.span_id in spans else None,
                   "usage": s.attributes.get("langfuse.observation.usage_details")}
                  for s in spans.values()]))
'''


def test_our_spans_nest_and_record_the_generation():
    env = {**os.environ, "LANGFUSE_PUBLIC_KEY": "pk-lf-test", "LANGFUSE_SECRET_KEY": "sk-lf-test",
           "LANGFUSE_BASE_URL": "http://127.0.0.1:9", "LANGFUSE_HOST": "http://127.0.0.1:9",
           "LANGFUSE_TIMEOUT": "1", "PYTHONPATH": str(ROOT)}
    out = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT, env=env, capture_output=True,
                         text=True, timeout=120)
    spans = {s["name"]: s for s in json.loads(out.stdout.strip().splitlines()[-1])}
    assert set(spans) == {"vendor-run", "vendor-extraction", "bedrock-converse"}   # nothing outside a trace
    assert spans["vendor-extraction"]["parent"] == "vendor-run"
    assert spans["bedrock-converse"]["parent"] == "vendor-extraction"
    assert spans["bedrock-converse"]["type"] == "generation"
    assert json.loads(spans["bedrock-converse"]["usage"]) == {"input": 11, "output": 7}


def test_no_hand_opened_spans_left():
    # one way to open a span in our code: @observe (the LangChain callback covers the graph)
    for path in [*ROOT.glob("novaops/**/*.py"), *ROOT.glob("evals/*.py"), *ROOT.glob("scripts/*.py")]:
        assert "start_as_current_observation" not in path.read_text(encoding="utf-8"), path
