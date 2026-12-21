"""Local/Gradio Space UI. Evaluation never submits automatically."""
import json
import os
import gradio as gr
from gaia_agent.agent import Agent

def solve(question, file):
    if not question.strip():
        return 'Enter a question.', {}
    result = Agent().solve(question,file)
    return result['answer'] or result['status'],result

with gr.Blocks() as demo:
    gr.Markdown('# GAIA Research Agent\nLocal-first research with source and tool traces. No automatic leaderboard submission.')
    question = gr.Textbox(label='Question',lines=4)
    file = gr.File(label='Optional attachment',type='filepath')
    button = gr.Button('Solve')
    answer = gr.Textbox(label='Answer')
    trace = gr.JSON(label='Execution trace')
    button.click(solve,[question,file],[answer,trace],concurrency_limit=1)
if __name__=='__main__':
    demo.launch(server_name='0.0.0.0' if os.getenv('SPACE_ID') else '127.0.0.1')
