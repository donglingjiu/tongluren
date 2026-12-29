"""回填缺失 embedding 的历史记忆（复用现有 llm_client，无新依赖）"""
import asyncio, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from app.database import SessionLocal
from app.models import MemoryEntry
from app.services.llm_client import llm

def main():
    db = SessionLocal()
    fixed = total = 0
    try:
        rows = db.query(MemoryEntry).order_by(MemoryEntry.id.desc()).limit(500).all()
        for r in rows:
            total += 1
            if not r.embedding:
                emb = asyncio.run(llm.embed([r.content]))
                if emb:
                    r.embedding = emb[0]
                    fixed += 1
        db.commit()
        print(f"检查 {total} 条记忆，成功回填向量 {fixed} 条")
    finally:
        db.close()

if __name__ == "__main__":
    main()
