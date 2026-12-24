import json
from pathlib import Path
import gradio as gr
from engine import rank
def ask(question,run):
    p=Path(run)/"pages.json"
    if not p.exists():return "Run ingestion first.",[]
    pages=json.loads(p.read_text())
    hits=rank(pages,question,2,True)
    text="\n\n".join(f"### {p['doc']} · Page {p['page']}\n{p['enriched']}\n\nLinks: {p.get('links',[])}" for p in hits)
    return text,[[p["doc"],p["page"],p.get("reader")] for p in hits]
gr.Interface(ask,[gr.Textbox(label="Question"),gr.Textbox(value="runs/patram",label="Run folder")],
             [gr.Markdown(),gr.Dataframe(headers=["Document","Page","Reader"])],
             title="LinkPatram evidence explorer",description="Inspect retrieved text and page relationships. This UI uses lexical retrieval. The evaluation workflow runs dense hybrid retrieval and Patram visual answers.").launch()
