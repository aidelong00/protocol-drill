# Protocol text extraction

Builds the `PROTOS` data (treatment protocols) from the user's 2026-27 Protocol Packet PDF (not in the repo).

    mkdir -p /home/claude/pk && cp <packet>.pdf /home/claude/pk/packet.pdf
    cp tools/protocols/*.py tools/protocols/spec.json /home/claude/pk/ && cd /home/claude/pk && python3 build.py

Outputs `protos.json` and `coverage.txt` (characters on the listed pages that no region captured, outside headers and
footers; it should be empty). `spec.json` maps each protocol to its pages: `main` (first page, BLS|ALS table),
`cont` (continuation table), `box` (single box, ALS by default), `rows` (explicit regions with stage and level);
`excl` boxes are left out (charts). Convert to the app's line with:

    python3 -c "import json;ps=json.load(open('protos.json'));print('const PROTOS='+json.dumps([{'id':p['id'],'num':p['num'],'t':p['title'],'g':p['grp'],'parts':[[x['stage'],x['lvl'],x['text']] for x in p['parts']],'n':p['notes']} for p in ps],ensure_ascii=False,separators=(',',':'))+';')"
