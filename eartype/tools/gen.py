# Озвучивает каждую фразу тренажёра EarType отдельным mp3 (бесплатные голоса Microsoft Edge).
# Уже готовые файлы пропускает, поэтому новые истории добавляются без переозвучки старых.
import asyncio, json, os, sys
import edge_tts
ROOT = os.path.join(os.path.dirname(__file__), '..')
jobs = json.load(open(os.path.join(ROOT, 'tools', 'phrases.json'), encoding='utf-8'))
todo = [j for j in jobs if not os.path.exists(os.path.join(ROOT, j['file']))]
print(f'всего {len(jobs)}, озвучить {len(todo)}')
sem = asyncio.Semaphore(6); fails = []
async def one(j):
    out = os.path.join(ROOT, j['file']); os.makedirs(os.path.dirname(out), exist_ok=True)
    err = None
    async with sem:
        for attempt in range(4):
            try:
                await edge_tts.Communicate(j['text'], j['voice']).save(out + '.tmp')
                if os.path.getsize(out + '.tmp') > 1000:
                    os.replace(out + '.tmp', out); return
            except Exception as e:
                err = e
            await asyncio.sleep(2 + attempt * 3)
        fails.append(j['file']); print('НЕ ВЫШЛО', j['file'], err)
async def main(): await asyncio.gather(*(one(j) for j in todo))
asyncio.run(main())
print('ошибок:', len(fails)); sys.exit(1 if len(fails) > len(todo) // 10 else 0)
