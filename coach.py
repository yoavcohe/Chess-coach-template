import datetime as dt
import io, json, os, pathlib, time
from zoneinfo import ZoneInfo
import requests
import chess, chess.pgn, chess.engine

USER = os.environ.get('CHESS_USERNAME', '').strip().lower()
if not USER: raise SystemExit('Set CHESS_USERNAME in repository Actions variables')
BASE = f'https://api.chess.com/pub/player/{USER}'
ROOT = pathlib.Path('reports') / USER
TZ = ZoneInfo(os.environ.get('CHESS_TIMEZONE') or 'Asia/Jerusalem')
session = requests.Session()
session.headers['User-Agent'] = f'Personal chess coach ({USER}; github.com/yoavcohe/Chess-coach-template)'

def fetch(path):
    for attempt in range(4):
        try:
            r = session.get(BASE + path, timeout=45)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            if attempt == 3: raise
            time.sleep(2 ** attempt)

def analyze(game, engine):
    pgn = chess.pgn.read_game(io.StringIO(game['pgn']))
    if pgn is None or pgn.errors: raise ValueError('Invalid PGN')
    white = game['white']['username'].lower() == USER
    color = chess.WHITE if white else chess.BLACK
    board = pgn.board()
    moves = []
    for move in pgn.mainline_moves():
        if board.turn == color:
            best = engine.analyse(board, chess.engine.Limit(depth=13))
            played = engine.analyse(board, chess.engine.Limit(depth=13), root_moves=[move])
            a = best['score'].pov(color).score(mate_score=10000)
            b = played['score'].pov(color).score(mate_score=10000)
            moves.append(dict(number=board.fullmove_number, fen=board.fen(), played=board.san(move), best=board.san(best['pv'][0]), best_cp=a, played_cp=b, loss_cp=max(0,a-b)))
        board.push(move)
    return dict(url=game['url'], end_time=game['end_time'], time_class=game['time_class'], color='white' if white else 'black', rating=game['white' if white else 'black']['rating'], result=game['white' if white else 'black']['result'], opening=pgn.headers.get('ECOUrl',pgn.headers.get('ECO')), pgn=game['pgn'], moves=moves)

def main():
    ROOT.mkdir(exist_ok=True)
    now=dt.datetime.now(TZ)
    cutoff=now-dt.timedelta(days=14)
    months={(cutoff.year,cutoff.month),(now.year,now.month)}
    games={}
    for y,m in sorted(months):
        for g in fetch(f'/games/{y}/{m:02}')['games']:
            if g['end_time']>=cutoff.timestamp() and g.get('rules')=='chess': games[g['url']]=g
    cache_path=ROOT/'games.json'
    cache={g['url']:g for g in json.loads(cache_path.read_text())} if cache_path.exists() else {}
    with chess.engine.SimpleEngine.popen_uci(os.environ.get('STOCKFISH','/usr/games/stockfish')) as engine:
        for url,g in sorted(games.items(),key=lambda x:x[1]['end_time']):
            if url not in cache: cache[url]=analyze(g,engine)
    all_games=sorted(cache.values(),key=lambda g:g['end_time'])
    cache_path.write_text(json.dumps(all_games,indent=2))
    def summary(start,end):
        selected=[g for g in all_games if start.timestamp()<=g['end_time']<end.timestamp()]
        out={}
        for g in selected:
            s=out.setdefault(g['time_class'],dict(games=0,wins=0,draws=0,losses=0,first_rating=g['rating'],last_rating=g['rating']))
            s['games']+=1;s['last_rating']=g['rating'];r=g['result']
            s['wins' if r=='win' else 'draws' if r in {'agreed','repetition','stalemate','insufficient','50move','timevsinsufficient'} else 'losses']+=1
        return out
    report=dict(generated_at=now.isoformat(),stats=fetch('/stats'),daily=summary(now-dt.timedelta(days=1),now),week=summary(now-dt.timedelta(days=7),now),previous_week=summary(now-dt.timedelta(days=14),now-dt.timedelta(days=7)),games=[g for g in all_games if g['end_time']>=(now-dt.timedelta(days=1)).timestamp()])
    report['username'] = USER
    report['engine_depth'] = 13
    report['generated_at'] = dt.datetime.now(TZ).isoformat()
    pathlib.Path('reports/latest.json').write_text(json.dumps(report,indent=2))

if __name__=='__main__': main()
