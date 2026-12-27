"""Harmless temporary dataset for verifying the hosted authentication gate."""
import json
from datetime import datetime,timezone
from pathlib import Path

def main():
    p=Path('web/data/latest.json')
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps({'version':1,'hosted_mode':True,'updated_at':datetime.now(timezone.utc).isoformat(),'articles':[],'top_ids':[],'markets':[],'sources':[],'quality':'live','summary_mode':'rules','note':'Vérification technique — aucune donnée réelle'},ensure_ascii=False),encoding='utf-8')
if __name__=='__main__':main()
