import os
from config import PROMPT_ROOT, DIMENSIONS

"""
templates.py
負責從 ./prompts 子資料夾載入所有 prompt 範本

結構範例:
prompts/
  analyze.txt
  vocab/
    A/
      x.txt
      y.txt
    B/
      z.txt
  grammar/
    A/
      tense.txt
"""

def load_template(dimension: str, sub_dimension: str, template_name: str) -> str:
    """
    只讀取單一範本，結構為 prompts/<dimension>/<sub_dimension>/<template_name>.txt

    dimension: 'vocab'
    sub_dimension: 'A'
    template_name: 'x'

    對應路徑: prompts/vocab/A/x.txt
    """
    if dimension == 'analyze':
        path = os.path.join(PROMPT_ROOT, 'analyze.txt')
    else:
        path = os.path.join(PROMPT_ROOT, dimension, sub_dimension, f"{template_name}.txt")
    if not os.path.isfile(path):
        raise FileNotFoundError(f"Template not found: {path}")
    with open(path, encoding='utf-8') as f:
        return f.read().strip()