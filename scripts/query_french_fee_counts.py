import os
from sqlalchemy import create_engine, text
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for line in (root/'.env').read_text(encoding='utf-8-sig').splitlines():
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); os.environ.setdefault(k,v)
with create_engine(os.environ['DATABASE_URL']).connect() as c:
    print(c.execute(text('SELECT transaction_type, COUNT(*) FROM french_banking.transactions GROUP BY transaction_type ORDER BY 1')).all())
    print('fee', c.execute(text("SELECT COUNT(*) FROM french_banking.transactions WHERE transaction_type='fee'")).scalar_one())
