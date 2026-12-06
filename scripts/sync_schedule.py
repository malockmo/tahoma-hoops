"""Publish a minimal games-only snapshot. Never publish the feed URL or descriptions."""
import datetime as dt, json, os, re, sys, urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
PAC=ZoneInfo('America/Los_Angeles')
def unescape(s):
    return re.sub(r'\\([nN,;\\])',lambda m:'\n' if m[1].lower()=='n' else m[1],s)
def parse(raw):
    raw=re.sub(r'\r?\n[ \t]','',raw)
    if 'BEGIN:VCALENDAR' not in raw or 'END:VCALENDAR' not in raw: raise ValueError('Invalid calendar')
    games={}
    for block in re.findall(r'BEGIN:VEVENT\s*\n(.*?)\nEND:VEVENT',raw,re.S):
        p={}
        for line in block.splitlines():
            if ':' in line:
                k,v=line.split(':',1);p[k.split(';')[0]]=unescape(v)
        title=p.get('SUMMARY',''); start=p.get('DTSTART',''); loc=p.get('LOCATION','')
        named=re.match(r'^Game:\s*4th Boys Gold\s+vs\.?\s*(.+)',title,re.I)
        tour=bool(re.match(r'^4th Boys Gold .*Tournament',title,re.I) and 'hold' not in title.lower() and 'placeholder' not in title.lower().replace(' ', '') and loc and loc.upper()!='TBD' and 'T' in start)
        if not (named or tour) or not p.get('UID') or not start: continue
        if 'T' not in start: continue
        when=dt.datetime.strptime(start,'%Y%m%dT%H%M%SZ').replace(tzinfo=dt.timezone.utc) if start.endswith('Z') else dt.datetime.strptime(start,'%Y%m%dT%H%M%S').replace(tzinfo=PAC)
        opponent=re.sub(r'\s*\(Arrive .*?\)\s*$','',named[1]).strip() if named else 'TBD'
        arrival=re.search(r'Arrival: (\d+) minutes? early',p.get('DESCRIPTION',''),re.I)
        uniform=re.search(r'^Uniform: (.+)$',p.get('DESCRIPTION',''),re.M)
        # Minimize data: omit private notes, deep links, coordinates from public feed.
        # Keep venue and time because directions and game matching require them.
        games[p['UID']]={'uid':p['UID'],'opponent':opponent,'start':when.isoformat().replace('+00:00','Z'),'date':when.astimezone(PAC).date().isoformat(),'venue':loc,'arrivalMinutes':int(arrival[1]) if arrival else None,'uniform':uniform[1].strip() if uniform and uniform[1].strip() in ('Black','White') else '', 'duration':p.get('DURATION',''),'tournament':re.sub(r'\s*\(Arrive .*?\)\s*$','',title).replace('4th Boys Gold ','',1) if tour else '', 'status':p.get('STATUS','CONFIRMED')}
    return sorted(games.values(),key=lambda g:g['start'])
def main():
    if len(sys.argv)>1: raw=Path(sys.argv[1]).read_text(encoding='utf-8-sig')
    else:
        url=os.environ.get('TEAMSNAP_CALENDAR_URL','')
        if not url.startswith('https://calendar-api.teamsnap.com/v1/team.ics?'): raise SystemExit('Team calendar secret missing or invalid')
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'TahomaHoopsCalendar/1.0'}),timeout=30) as res: raw=res.read(2_000_000).decode('utf-8-sig')
        except Exception: raise SystemExit('Calendar fetch failed; previous schedule retained') from None
    games=parse(raw)
    if not games: raise SystemExit('No games found; previous schedule retained')
    target=ROOT/'schedule.json'; old=json.loads(target.read_text()) if target.exists() else {}
    if old.get('games')==games: print('Schedule unchanged');return
    target.write_text(json.dumps({'schema':1,'updatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'games':games},indent=2)+'\n')
    print(f'Published {len(games)} games')
if __name__=='__main__': main()
